// Calisthenics Coach Pro - Client-side JavaScript

// PWA Installation and Service Worker Registration
class PWAManager {
    constructor() {
        this.deferredPrompt = null;
        this.init();
    }

    async init() {
        // Register service worker
        if ('serviceWorker' in navigator) {
            try {
                const registration = await navigator.serviceWorker.register('/sw.js');
                console.log('Service Worker registered successfully:', registration);
                
                // Handle service worker updates
                registration.addEventListener('updatefound', () => {
                    const newWorker = registration.installing;
                    newWorker.addEventListener('statechange', () => {
                        if (newWorker.state === 'installed' && navigator.serviceWorker.controller) {
                            this.showUpdateNotification();
                        }
                    });
                });
            } catch (error) {
                console.error('Service Worker registration failed:', error);
            }
        }

        // Handle PWA install prompt
        window.addEventListener('beforeinstallprompt', (e) => {
            e.preventDefault();
            this.deferredPrompt = e;
            this.showInstallButton();
        });

        // Handle PWA installation
        window.addEventListener('appinstalled', () => {
            console.log('PWA installed successfully');
            this.hideInstallButton();
        });
    }

    showInstallButton() {
        const installButton = document.getElementById('pwa-install-btn');
        if (installButton) {
            installButton.style.display = 'block';
            installButton.addEventListener('click', () => this.installPWA());
        }
    }

    hideInstallButton() {
        const installButton = document.getElementById('pwa-install-btn');
        if (installButton) {
            installButton.style.display = 'none';
        }
    }

    async installPWA() {
        if (this.deferredPrompt) {
            this.deferredPrompt.prompt();
            const { outcome } = await this.deferredPrompt.userChoice;
            console.log(`PWA install outcome: ${outcome}`);
            this.deferredPrompt = null;
            this.hideInstallButton();
        }
    }

    showUpdateNotification() {
        // Show update notification to user
        if (confirm('A new version is available. Reload to update?')) {
            window.location.reload();
        }
    }
}

// Camera and MediaPipe Integration
class CameraManager {
    constructor() {
        this.stream = null;
        this.isActive = false;
    }

    async startCamera(videoElement) {
        try {
            this.stream = await navigator.mediaDevices.getUserMedia({
                video: {
                    width: { ideal: 1280 },
                    height: { ideal: 720 },
                    facingMode: 'user'
                },
                audio: false
            });
            
            videoElement.srcObject = this.stream;
            this.isActive = true;
            return true;
        } catch (error) {
            console.error('Camera access failed:', error);
            return false;
        }
    }

    stopCamera() {
        if (this.stream) {
            this.stream.getTracks().forEach(track => track.stop());
            this.stream = null;
            this.isActive = false;
        }
    }

    async switchCamera() {
        if (this.isActive) {
            this.stopCamera();
            // Switch between front and back camera
            const facingMode = this.currentFacingMode === 'user' ? 'environment' : 'user';
            this.currentFacingMode = facingMode;
            // Restart with new facing mode
            return this.startCamera();
        }
    }
}

// Offline Data Management
class OfflineManager {
    constructor() {
        this.dbName = 'CalisthenicsCoachPro';
        this.version = 1;
        this.db = null;
        this.init();
    }

    async init() {
        return new Promise((resolve, reject) => {
            const request = indexedDB.open(this.dbName, this.version);
            
            request.onerror = () => reject(request.error);
            request.onsuccess = () => {
                this.db = request.result;
                resolve(this.db);
            };
            
            request.onupgradeneeded = (event) => {
                const db = event.target.result;
                
                // Create object stores
                if (!db.objectStoreNames.contains('workouts')) {
                    const workoutStore = db.createObjectStore('workouts', { keyPath: 'id', autoIncrement: true });
                    workoutStore.createIndex('date', 'date', { unique: false });
                }
                
                if (!db.objectStoreNames.contains('nutrition')) {
                    const nutritionStore = db.createObjectStore('nutrition', { keyPath: 'id', autoIncrement: true });
                    nutritionStore.createIndex('date', 'date', { unique: false });
                }
                
                if (!db.objectStoreNames.contains('progress')) {
                    db.createObjectStore('progress', { keyPath: 'id', autoIncrement: true });
                }
            };
        });
    }

    async saveWorkout(workoutData) {
        const transaction = this.db.transaction(['workouts'], 'readwrite');
        const store = transaction.objectStore('workouts');
        return store.add({
            ...workoutData,
            timestamp: Date.now(),
            synced: false
        });
    }

    async saveNutritionData(nutritionData) {
        const transaction = this.db.transaction(['nutrition'], 'readwrite');
        const store = transaction.objectStore('nutrition');
        return store.add({
            ...nutritionData,
            timestamp: Date.now(),
            synced: false
        });
    }

    async getUnsyncedData() {
        const workouts = await this.getUnsyncedWorkouts();
        const nutrition = await this.getUnsyncedNutrition();
        return { workouts, nutrition };
    }

    async getUnsyncedWorkouts() {
        const transaction = this.db.transaction(['workouts'], 'readonly');
        const store = transaction.objectStore('workouts');
        const request = store.getAll();
        
        return new Promise((resolve) => {
            request.onsuccess = () => {
                const workouts = request.result.filter(w => !w.synced);
                resolve(workouts);
            };
        });
    }

    async getUnsyncedNutrition() {
        const transaction = this.db.transaction(['nutrition'], 'readonly');
        const store = transaction.objectStore('nutrition');
        const request = store.getAll();
        
        return new Promise((resolve) => {
            request.onsuccess = () => {
                const nutrition = request.result.filter(n => !n.synced);
                resolve(nutrition);
            };
        });
    }
}

// Notification Manager
class NotificationManager {
    constructor() {
        this.permission = Notification.permission;
        this.init();
    }

    async init() {
        if (this.permission === 'default') {
            this.permission = await Notification.requestPermission();
        }
    }

    async scheduleWorkoutReminder(time, message) {
        if (this.permission === 'granted' && 'serviceWorker' in navigator) {
            const registration = await navigator.serviceWorker.ready;
            
            // Schedule notification
            registration.showNotification('Workout Reminder', {
                body: message,
                icon: '/static/images/icon-192.png',
                badge: '/static/images/icon-192.png',
                tag: 'workout-reminder',
                requireInteraction: true,
                actions: [
                    { action: 'start', title: 'Start Workout' },
                    { action: 'snooze', title: 'Snooze 10min' }
                ]
            });
        }
    }

    async scheduleMealReminder(time, message) {
        if (this.permission === 'granted' && 'serviceWorker' in navigator) {
            const registration = await navigator.serviceWorker.ready;
            
            registration.showNotification('Meal Reminder', {
                body: message,
                icon: '/static/images/icon-192.png',
                badge: '/static/images/icon-192.png',
                tag: 'meal-reminder',
                actions: [
                    { action: 'log', title: 'Log Meal' },
                    { action: 'dismiss', title: 'Dismiss' }
                ]
            });
        }
    }
}

// Touch Gesture Handler
class GestureManager {
    constructor() {
        this.touchStartX = 0;
        this.touchStartY = 0;
        this.touchEndX = 0;
        this.touchEndY = 0;
        this.minSwipeDistance = 50;
        this.init();
    }

    init() {
        document.addEventListener('touchstart', (e) => this.handleTouchStart(e), { passive: true });
        document.addEventListener('touchend', (e) => this.handleTouchEnd(e), { passive: true });
    }

    handleTouchStart(e) {
        this.touchStartX = e.changedTouches[0].screenX;
        this.touchStartY = e.changedTouches[0].screenY;
    }

    handleTouchEnd(e) {
        this.touchEndX = e.changedTouches[0].screenX;
        this.touchEndY = e.changedTouches[0].screenY;
        this.handleSwipe();
    }

    handleSwipe() {
        const deltaX = this.touchEndX - this.touchStartX;
        const deltaY = this.touchEndY - this.touchStartY;
        
        if (Math.abs(deltaX) > Math.abs(deltaY) && Math.abs(deltaX) > this.minSwipeDistance) {
            if (deltaX > 0) {
                this.onSwipeRight();
            } else {
                this.onSwipeLeft();
            }
        } else if (Math.abs(deltaY) > this.minSwipeDistance) {
            if (deltaY > 0) {
                this.onSwipeDown();
            } else {
                this.onSwipeUp();
            }
        }
    }

    onSwipeLeft() {
        // Navigate to next page/section
        console.log('Swipe left detected');
    }

    onSwipeRight() {
        // Navigate to previous page/section
        console.log('Swipe right detected');
    }

    onSwipeUp() {
        // Scroll up or show more content
        console.log('Swipe up detected');
    }

    onSwipeDown() {
        // Scroll down or refresh
        console.log('Swipe down detected');
    }
}

// Initialize all managers when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.pwaManager = new PWAManager();
    window.cameraManager = new CameraManager();
    window.offlineManager = new OfflineManager();
    window.notificationManager = new NotificationManager();
    window.gestureManager = new GestureManager();
    
    console.log('Calisthenics Coach Pro - Client initialized');
});

// Export for use in Streamlit
window.CalisthenicsCoachPro = {
    PWAManager,
    CameraManager,
    OfflineManager,
    NotificationManager,
    GestureManager
};