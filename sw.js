// Calisthenics Coach Pro - Enhanced Service Worker
// Provides comprehensive offline functionality and caching for PWA

const CACHE_NAME = 'calisthenics-coach-pro-v2';
const STATIC_CACHE_URLS = [
  '/',
  '/manifest.json',
  '/static/css/styles.css',
  '/static/js/app.js',
  '/static/images/icon-192.png',
  '/static/images/icon-512.png'
];

// API endpoints to cache with different strategies
const API_CACHE_CONFIG = {
  'exercise-apis': {
    pattern: /api\/(exercise|workout)/,
    strategy: 'network-first',
    maxAge: 24 * 60 * 60 * 1000 // 24 hours
  },
  'nutrition-apis': {
    pattern: /api\/(nutrition|food)/,
    strategy: 'network-first', 
    maxAge: 12 * 60 * 60 * 1000 // 12 hours
  },
  'user-data': {
    pattern: /api\/(profile|progress)/,
    strategy: 'cache-first',
    maxAge: 7 * 24 * 60 * 60 * 1000 // 7 days
  }
};

// Offline fallback responses
const OFFLINE_FALLBACKS = {
  '/api/exercise': {
    exercises: [
      {
        id: 'offline-1',
        name: 'Push-ups',
        category: 'push',
        equipment: 'none',
        difficulty: 'beginner',
        instructions: ['Start in plank position', 'Lower chest to ground', 'Push back up'],
        sets: 3,
        reps: 10
      },
      {
        id: 'offline-2', 
        name: 'Squats',
        category: 'legs',
        equipment: 'none',
        difficulty: 'beginner',
        instructions: ['Stand with feet shoulder-width apart', 'Lower into squat', 'Return to standing'],
        sets: 3,
        reps: 15
      }
    ]
  },
  '/api/nutrition': {
    foods: [
      { name: 'Rice', calories: 130, protein: 2.7, carbs: 28, fat: 0.3 },
      { name: 'Dal', calories: 116, protein: 9, carbs: 20, fat: 0.4 },
      { name: 'Roti', calories: 71, protein: 3, carbs: 15, fat: 0.4 }
    ]
  }
};

// Install event - cache static resources
self.addEventListener('install', (event) => {
  console.log('Service Worker: Installing v2...');
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => {
        console.log('Service Worker: Caching static files');
        return cache.addAll(STATIC_CACHE_URLS);
      })
      .then(() => {
        console.log('Service Worker: Installation complete');
        return self.skipWaiting();
      })
      .catch((error) => {
        console.error('Service Worker: Installation failed', error);
      })
  );
});

// Activate event - clean up old caches
self.addEventListener('activate', (event) => {
  console.log('Service Worker: Activating v2...');
  event.waitUntil(
    caches.keys()
      .then((cacheNames) => {
        return Promise.all(
          cacheNames.map((cacheName) => {
            if (cacheName !== CACHE_NAME) {
              console.log('Service Worker: Deleting old cache', cacheName);
              return caches.delete(cacheName);
            }
          })
        );
      })
      .then(() => {
        console.log('Service Worker: Activation complete');
        return self.clients.claim();
      })
  );
});

// Enhanced fetch event with multiple caching strategies
self.addEventListener('fetch', (event) => {
  const { request } = event;
  const url = new URL(request.url);

  // Handle API requests with appropriate strategy
  for (const [cacheName, config] of Object.entries(API_CACHE_CONFIG)) {
    if (config.pattern.test(url.pathname)) {
      event.respondWith(handleAPIRequest(request, cacheName, config));
      return;
    }
  }

  // Handle static resources with cache-first strategy
  event.respondWith(
    caches.match(request)
      .then((cachedResponse) => {
        if (cachedResponse) {
          return cachedResponse;
        }
        
        return fetch(request)
          .then((response) => {
            // Cache successful responses
            if (response.ok && request.method === 'GET') {
              const responseClone = response.clone();
              caches.open(CACHE_NAME)
                .then((cache) => {
                  cache.put(request, responseClone);
                });
            }
            return response;
          })
          .catch(() => {
            // Offline fallback for documents
            if (request.destination === 'document') {
              return caches.match('/');
            }
            
            // Return offline fallback for API requests
            const fallback = getOfflineFallback(url.pathname);
            if (fallback) {
              return new Response(JSON.stringify(fallback), {
                headers: { 'Content-Type': 'application/json' }
              });
            }
            
            throw new Error('No offline fallback available');
          });
      })
  );
});

// Handle API requests with different caching strategies
async function handleAPIRequest(request, cacheName, config) {
  const cache = await caches.open(cacheName);
  
  if (config.strategy === 'network-first') {
    try {
      const networkResponse = await fetch(request);
      
      if (networkResponse.ok) {
        // Cache successful response with timestamp
        const responseToCache = networkResponse.clone();
        const responseWithTimestamp = await addTimestampToResponse(responseToCache);
        cache.put(request, responseWithTimestamp);
        return networkResponse;
      }
      
      throw new Error('Network response not ok');
    } catch (error) {
      console.log('Network failed, trying cache:', error);
      const cachedResponse = await cache.match(request);
      
      if (cachedResponse) {
        const isExpired = await isResponseExpired(cachedResponse, config.maxAge);
        if (!isExpired) {
          return cachedResponse;
        }
      }
      
      // Return offline fallback
      const fallback = getOfflineFallback(new URL(request.url).pathname);
      if (fallback) {
        return new Response(JSON.stringify(fallback), {
          headers: { 'Content-Type': 'application/json' }
        });
      }
      
      throw error;
    }
  } else if (config.strategy === 'cache-first') {
    const cachedResponse = await cache.match(request);
    
    if (cachedResponse) {
      const isExpired = await isResponseExpired(cachedResponse, config.maxAge);
      if (!isExpired) {
        // Update cache in background
        fetch(request).then(response => {
          if (response.ok) {
            addTimestampToResponse(response.clone()).then(timestampedResponse => {
              cache.put(request, timestampedResponse);
            });
          }
        }).catch(() => {});
        
        return cachedResponse;
      }
    }
    
    // Try network if cache miss or expired
    try {
      const networkResponse = await fetch(request);
      if (networkResponse.ok) {
        const responseToCache = networkResponse.clone();
        const responseWithTimestamp = await addTimestampToResponse(responseToCache);
        cache.put(request, responseWithTimestamp);
        return networkResponse;
      }
    } catch (error) {
      if (cachedResponse) {
        return cachedResponse; // Return expired cache as fallback
      }
    }
    
    // Final fallback
    const fallback = getOfflineFallback(new URL(request.url).pathname);
    if (fallback) {
      return new Response(JSON.stringify(fallback), {
        headers: { 'Content-Type': 'application/json' }
      });
    }
    
    throw new Error('No cache or network available');
  }
}

// Add timestamp to response for expiration checking
async function addTimestampToResponse(response) {
  const body = await response.text();
  const headers = new Headers(response.headers);
  headers.set('sw-cached-at', Date.now().toString());
  
  return new Response(body, {
    status: response.status,
    statusText: response.statusText,
    headers: headers
  });
}

// Check if cached response is expired
async function isResponseExpired(response, maxAge) {
  const cachedAt = response.headers.get('sw-cached-at');
  if (!cachedAt) return true;
  
  const age = Date.now() - parseInt(cachedAt);
  return age > maxAge;
}

// Get offline fallback data
function getOfflineFallback(pathname) {
  for (const [path, data] of Object.entries(OFFLINE_FALLBACKS)) {
    if (pathname.includes(path.replace('/api/', ''))) {
      return data;
    }
  }
  return null;
}

// Enhanced background sync for offline actions
self.addEventListener('sync', (event) => {
  console.log('Service Worker: Background sync triggered', event.tag);
  
  if (event.tag === 'workout-sync') {
    event.waitUntil(syncWorkoutData());
  } else if (event.tag === 'nutrition-sync') {
    event.waitUntil(syncNutritionData());
  } else if (event.tag === 'progress-sync') {
    event.waitUntil(syncProgressData());
  }
});

// Sync workout data when back online
async function syncWorkoutData() {
  try {
    console.log('Service Worker: Syncing workout data...');
    
    // Get unsynced workout data from IndexedDB
    const unsyncedWorkouts = await getUnsyncedData('workouts');
    
    for (const workout of unsyncedWorkouts) {
      try {
        const response = await fetch('/api/workouts', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(workout)
        });
        
        if (response.ok) {
          await markAsSynced('workouts', workout.id);
          console.log('Workout synced:', workout.id);
        }
      } catch (error) {
        console.error('Failed to sync workout:', workout.id, error);
      }
    }
  } catch (error) {
    console.error('Service Worker: Workout sync failed', error);
  }
}

// Sync nutrition data when back online
async function syncNutritionData() {
  try {
    console.log('Service Worker: Syncing nutrition data...');
    
    const unsyncedNutrition = await getUnsyncedData('nutrition');
    
    for (const nutrition of unsyncedNutrition) {
      try {
        const response = await fetch('/api/nutrition', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(nutrition)
        });
        
        if (response.ok) {
          await markAsSynced('nutrition', nutrition.id);
          console.log('Nutrition data synced:', nutrition.id);
        }
      } catch (error) {
        console.error('Failed to sync nutrition:', nutrition.id, error);
      }
    }
  } catch (error) {
    console.error('Service Worker: Nutrition sync failed', error);
  }
}

// Sync progress data when back online
async function syncProgressData() {
  try {
    console.log('Service Worker: Syncing progress data...');
    
    const unsyncedProgress = await getUnsyncedData('progress');
    
    for (const progress of unsyncedProgress) {
      try {
        const response = await fetch('/api/progress', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(progress)
        });
        
        if (response.ok) {
          await markAsSynced('progress', progress.id);
          console.log('Progress data synced:', progress.id);
        }
      } catch (error) {
        console.error('Failed to sync progress:', progress.id, error);
      }
    }
  } catch (error) {
    console.error('Service Worker: Progress sync failed', error);
  }
}

// Helper functions for IndexedDB operations
async function getUnsyncedData(storeName) {
  return new Promise((resolve) => {
    // This would integrate with the IndexedDB implementation
    // For now, return empty array
    resolve([]);
  });
}

async function markAsSynced(storeName, id) {
  return new Promise((resolve) => {
    // This would mark the item as synced in IndexedDB
    resolve();
  });
}

// Enhanced push notification handling
self.addEventListener('push', (event) => {
  let options = {
    body: 'Time for your workout!',
    icon: '/static/images/icon-192.png',
    badge: '/static/images/icon-192.png',
    vibrate: [200, 100, 200],
    data: {
      dateOfArrival: Date.now(),
      primaryKey: 1
    },
    actions: [
      {
        action: 'start-workout',
        title: 'Start Workout',
        icon: '/static/images/workout-icon.png'
      },
      {
        action: 'snooze',
        title: 'Snooze 10min',
        icon: '/static/images/snooze-icon.png'
      },
      {
        action: 'dismiss',
        title: 'Dismiss',
        icon: '/static/images/dismiss-icon.png'
      }
    ],
    requireInteraction: true,
    tag: 'workout-reminder'
  };

  if (event.data) {
    try {
      const payload = event.data.json();
      options = { ...options, ...payload };
    } catch (error) {
      options.body = event.data.text();
    }
  }

  event.waitUntil(
    self.registration.showNotification('Calisthenics Coach Pro', options)
  );
});

// Enhanced notification click handling
self.addEventListener('notificationclick', (event) => {
  event.notification.close();

  const action = event.action;
  const data = event.notification.data;

  if (action === 'start-workout') {
    event.waitUntil(
      clients.openWindow('/?action=start-workout&type=' + (data.workoutType || 'general'))
    );
  } else if (action === 'snooze') {
    // Schedule another notification in 10 minutes
    event.waitUntil(
      scheduleSnoozeNotification(data)
    );
  } else if (action === 'dismiss') {
    // Just close the notification
    return;
  } else {
    // Default action - open the app
    event.waitUntil(
      clients.openWindow('/')
    );
  }
});

// Schedule snooze notification
async function scheduleSnoozeNotification(data) {
  setTimeout(() => {
    self.registration.showNotification('Calisthenics Coach Pro - Reminder', {
      body: 'Your snoozed workout reminder',
      icon: '/static/images/icon-192.png',
      badge: '/static/images/icon-192.png',
      tag: 'workout-snooze',
      data: data
    });
  }, 10 * 60 * 1000); // 10 minutes
}

// Performance monitoring
self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'PERFORMANCE_REPORT') {
    console.log('Performance report:', event.data.metrics);
    
    // Could send to analytics service
    if (event.data.metrics.loadTime > 3000) {
      console.warn('Slow performance detected:', event.data.metrics);
    }
  }
});

// Error handling and reporting
self.addEventListener('error', (event) => {
  console.error('Service Worker error:', event.error);
});

self.addEventListener('unhandledrejection', (event) => {
  console.error('Service Worker unhandled rejection:', event.reason);
});

console.log('Service Worker v2 loaded successfully');