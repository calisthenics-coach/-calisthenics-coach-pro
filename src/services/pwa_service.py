"""
Calisthenics Coach Pro - PWA Service
Handles Progressive Web App functionality integration with Streamlit
"""

import streamlit as st
import json
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import base64

class PWAService:
    """Service for PWA functionality and integration"""
    
    def __init__(self):
        self.initialize_pwa_state()
    
    def initialize_pwa_state(self):
        """Initialize PWA-related session state"""
        if 'pwa_installed' not in st.session_state:
            st.session_state.pwa_installed = False
        if 'notifications_enabled' not in st.session_state:
            st.session_state.notifications_enabled = False
        if 'offline_mode' not in st.session_state:
            st.session_state.offline_mode = False
        if 'pwa_install_prompt_shown' not in st.session_state:
            st.session_state.pwa_install_prompt_shown = False
    
    def inject_pwa_scripts(self):
        """Inject PWA-related JavaScript and HTML"""
        pwa_html = """
        <script>
        // PWA Installation Detection
        let deferredPrompt;
        let pwaInstalled = false;
        
        // Check if app is already installed
        if (window.matchMedia('(display-mode: standalone)').matches || 
            window.navigator.standalone === true) {
            pwaInstalled = true;
            console.log('PWA is installed');
        }
        
        // Listen for beforeinstallprompt event
        window.addEventListener('beforeinstallprompt', (e) => {
            e.preventDefault();
            deferredPrompt = e;
            
            // Show install button if not already shown
            if (!pwaInstalled) {
                showInstallButton();
            }
        });
        
        // Listen for app installed event
        window.addEventListener('appinstalled', () => {
            console.log('PWA was installed');
            pwaInstalled = true;
            hideInstallButton();
        });
        
        function showInstallButton() {
            const installBtn = document.getElementById('pwa-install-btn');
            if (installBtn) {
                installBtn.style.display = 'block';
            } else {
                // Create install button if it doesn't exist
                createInstallButton();
            }
        }
        
        function hideInstallButton() {
            const installBtn = document.getElementById('pwa-install-btn');
            if (installBtn) {
                installBtn.style.display = 'none';
            }
        }
        
        function createInstallButton() {
            const button = document.createElement('button');
            button.id = 'pwa-install-btn';
            button.innerHTML = '📱 Install App';
            button.className = 'pwa-install-button';
            button.onclick = installPWA;
            
            // Add to top of main content
            const mainContent = document.querySelector('.main');
            if (mainContent) {
                mainContent.insertBefore(button, mainContent.firstChild);
            }
        }
        
        async function installPWA() {
            if (deferredPrompt) {
                deferredPrompt.prompt();
                const { outcome } = await deferredPrompt.userChoice;
                console.log(`User response to install prompt: ${outcome}`);
                deferredPrompt = null;
                
                if (outcome === 'accepted') {
                    hideInstallButton();
                }
            }
        }
        
        // Service Worker Registration
        if ('serviceWorker' in navigator) {
            window.addEventListener('load', async () => {
                try {
                    const registration = await navigator.serviceWorker.register('/sw.js');
                    console.log('SW registered: ', registration);
                    
                    // Handle service worker updates
                    registration.addEventListener('updatefound', () => {
                        const newWorker = registration.installing;
                        newWorker.addEventListener('statechange', () => {
                            if (newWorker.state === 'installed' && navigator.serviceWorker.controller) {
                                showUpdateNotification();
                            }
                        });
                    });
                } catch (registrationError) {
                    console.log('SW registration failed: ', registrationError);
                }
            });
        }
        
        function showUpdateNotification() {
            if (confirm('A new version is available. Reload to update?')) {
                window.location.reload();
            }
        }
        
        // Notification Permission Request
        async function requestNotificationPermission() {
            if ('Notification' in window) {
                const permission = await Notification.requestPermission();
                return permission === 'granted';
            }
            return false;
        }
        
        // Schedule Notifications
        async function scheduleNotification(title, body, time, tag) {
            if ('serviceWorker' in navigator && 'Notification' in window) {
                const permission = await requestNotificationPermission();
                if (permission) {
                    const registration = await navigator.serviceWorker.ready;
                    
                    // Calculate delay
                    const now = new Date();
                    const notificationTime = new Date(time);
                    const delay = notificationTime.getTime() - now.getTime();
                    
                    if (delay > 0) {
                        setTimeout(() => {
                            registration.showNotification(title, {
                                body: body,
                                icon: '/static/images/icon-192.png',
                                badge: '/static/images/icon-192.png',
                                tag: tag,
                                requireInteraction: true,
                                vibrate: [200, 100, 200],
                                actions: [
                                    { action: 'open', title: 'Open App' },
                                    { action: 'dismiss', title: 'Dismiss' }
                                ]
                            });
                        }, delay);
                    }
                }
            }
        }
        
        // Touch Gesture Handling
        let touchStartX = 0;
        let touchStartY = 0;
        let touchEndX = 0;
        let touchEndY = 0;
        
        document.addEventListener('touchstart', (e) => {
            touchStartX = e.changedTouches[0].screenX;
            touchStartY = e.changedTouches[0].screenY;
        }, { passive: true });
        
        document.addEventListener('touchend', (e) => {
            touchEndX = e.changedTouches[0].screenX;
            touchEndY = e.changedTouches[0].screenY;
            handleSwipe();
        }, { passive: true });
        
        function handleSwipe() {
            const deltaX = touchEndX - touchStartX;
            const deltaY = touchEndY - touchStartY;
            const minSwipeDistance = 50;
            
            if (Math.abs(deltaX) > Math.abs(deltaY) && Math.abs(deltaX) > minSwipeDistance) {
                if (deltaX > 0) {
                    handleSwipeRight();
                } else {
                    handleSwipeLeft();
                }
            } else if (Math.abs(deltaY) > minSwipeDistance) {
                if (deltaY > 0) {
                    handleSwipeDown();
                } else {
                    handleSwipeUp();
                }
            }
        }
        
        function handleSwipeLeft() {
            // Navigate to next tab/section
            const tabs = document.querySelectorAll('[data-baseweb="tab"]');
            const activeTabs = document.querySelectorAll('[aria-selected="true"]');
            if (activeTabs.length > 0 && tabs.length > 1) {
                const currentIndex = Array.from(tabs).indexOf(activeTabs[0]);
                const nextIndex = (currentIndex + 1) % tabs.length;
                tabs[nextIndex].click();
            }
        }
        
        function handleSwipeRight() {
            // Navigate to previous tab/section
            const tabs = document.querySelectorAll('[data-baseweb="tab"]');
            const activeTabs = document.querySelectorAll('[aria-selected="true"]');
            if (activeTabs.length > 0 && tabs.length > 1) {
                const currentIndex = Array.from(tabs).indexOf(activeTabs[0]);
                const prevIndex = currentIndex === 0 ? tabs.length - 1 : currentIndex - 1;
                tabs[prevIndex].click();
            }
        }
        
        function handleSwipeUp() {
            // Scroll up or show more content
            window.scrollBy(0, -100);
        }
        
        function handleSwipeDown() {
            // Scroll down or refresh
            window.scrollBy(0, 100);
        }
        
        // Offline Detection
        window.addEventListener('online', () => {
            console.log('App is online');
            showConnectionStatus('online');
        });
        
        window.addEventListener('offline', () => {
            console.log('App is offline');
            showConnectionStatus('offline');
        });
        
        function showConnectionStatus(status) {
            const statusElement = document.getElementById('connection-status');
            if (statusElement) {
                statusElement.textContent = status === 'online' ? '🟢 Online' : '🔴 Offline';
                statusElement.className = status === 'online' ? 'status-online' : 'status-error';
            }
        }
        
        // Performance Monitoring
        function measurePerformance() {
            if ('performance' in window) {
                const navigation = performance.getEntriesByType('navigation')[0];
                const loadTime = navigation.loadEventEnd - navigation.loadEventStart;
                console.log(`Page load time: ${loadTime}ms`);
                
                // Report slow loading
                if (loadTime > 3000) {
                    console.warn('Slow page load detected');
                }
            }
        }
        
        // Initialize performance monitoring
        window.addEventListener('load', measurePerformance);
        
        // Expose functions globally for Streamlit integration
        window.PWAFunctions = {
            installPWA,
            requestNotificationPermission,
            scheduleNotification,
            showConnectionStatus,
            measurePerformance
        };
        </script>
        
        <style>
        .pwa-install-button {
            position: fixed;
            top: 20px;
            right: 20px;
            z-index: 1000;
            background: linear-gradient(45deg, var(--neon-green), var(--gold-accent));
            color: #000000;
            border: none;
            border-radius: var(--radius-md);
            padding: var(--spacing-sm) var(--spacing-md);
            font-family: var(--font-secondary);
            font-weight: 600;
            font-size: 0.9rem;
            cursor: pointer;
            box-shadow: 0 4px 20px rgba(0, 255, 136, 0.3);
            transition: all var(--transition-normal);
            display: none;
        }
        
        .pwa-install-button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 25px rgba(0, 255, 136, 0.4);
        }
        
        #connection-status {
            position: fixed;
            bottom: 20px;
            right: 20px;
            z-index: 1000;
            background: var(--glass-bg);
            border: var(--glass-border);
            border-radius: var(--radius-md);
            padding: var(--spacing-xs) var(--spacing-sm);
            font-family: var(--font-secondary);
            font-size: 0.8rem;
            backdrop-filter: var(--glass-backdrop);
        }
        
        /* PWA-specific responsive adjustments */
        @media (display-mode: standalone) {
            .pwa-install-button {
                display: none !important;
            }
            
            body {
                padding-top: env(safe-area-inset-top);
                padding-bottom: env(safe-area-inset-bottom);
            }
        }
        
        /* Touch-friendly improvements */
        @media (hover: none) and (pointer: coarse) {
            .stButton > button {
                min-height: 48px;
                font-size: 1rem;
            }
            
            .glass-card {
                padding: var(--spacing-lg);
            }
            
            /* Larger touch targets */
            .stSelectbox > div > div,
            .stTextInput > div > div > input {
                min-height: 48px;
            }
        }
        </style>
        
        <div id="connection-status">🟢 Online</div>
        """
        
        st.components.v1.html(pwa_html, height=0)
    
    def render_pwa_install_prompt(self):
        """Render PWA installation prompt"""
        if not st.session_state.pwa_install_prompt_shown:
            with st.container():
                col1, col2, col3 = st.columns([1, 2, 1])
                
                with col2:
                    st.info("""
                    📱 **Install Calisthenics Coach Pro**
                    
                    Get the best experience by installing our app on your device:
                    - ⚡ Faster loading
                    - 📱 Home screen access
                    - 🔔 Push notifications
                    - 📶 Offline functionality
                    """)
                    
                    col_a, col_b = st.columns(2)
                    
                    with col_a:
                        if st.button("📱 Install App", key="install_pwa_btn"):
                            st.session_state.pwa_install_prompt_shown = True
                            st.components.v1.html("""
                            <script>
                            if (window.PWAFunctions && window.PWAFunctions.installPWA) {
                                window.PWAFunctions.installPWA();
                            }
                            </script>
                            """, height=0)
                    
                    with col_b:
                        if st.button("❌ Maybe Later", key="dismiss_pwa_btn"):
                            st.session_state.pwa_install_prompt_shown = True
                            st.rerun()
    
    def setup_push_notifications(self, user_profile):
        """Setup push notifications for workouts and meals"""
        st.subheader("🔔 Notification Settings")
        
        # Notification preferences
        col1, col2 = st.columns(2)
        
        with col1:
            workout_notifications = st.checkbox(
                "Workout Reminders",
                value=True,
                help="Get notified before your scheduled workouts"
            )
            
            meal_notifications = st.checkbox(
                "Meal Reminders", 
                value=True,
                help="Get notified about mess timings and nutrition goals"
            )
        
        with col2:
            progress_notifications = st.checkbox(
                "Progress Updates",
                value=False,
                help="Weekly progress summaries and achievements"
            )
            
            motivation_notifications = st.checkbox(
                "Motivational Messages",
                value=False,
                help="Daily motivation and fitness tips"
            )
        
        if st.button("🔔 Enable Notifications", type="primary"):
            # JavaScript to request notification permission
            notification_js = f"""
            <script>
            async function setupNotifications() {{
                const permission = await window.PWAFunctions.requestNotificationPermission();
                if (permission) {{
                    alert('✅ Notifications enabled successfully!');
                    
                    // Schedule sample notifications based on user preferences
                    if ({str(workout_notifications).lower()}) {{
                        // Schedule workout reminders
                        const workoutTime = new Date();
                        workoutTime.setHours(18, 0, 0, 0); // 6 PM
                        
                        window.PWAFunctions.scheduleNotification(
                            'Workout Time! 💪',
                            'Time for your calisthenics session. Let\\'s crush those goals!',
                            workoutTime.toISOString(),
                            'workout-reminder'
                        );
                    }}
                    
                    if ({str(meal_notifications).lower()}) {{
                        // Schedule meal reminders
                        const mealTime = new Date();
                        mealTime.setHours(12, 0, 0, 0); // 12 PM
                        
                        window.PWAFunctions.scheduleNotification(
                            'Lunch Time! 🍽️',
                            'Don\\'t forget to optimize your mess meal choices for your fitness goals.',
                            mealTime.toISOString(),
                            'meal-reminder'
                        );
                    }}
                }} else {{
                    alert('❌ Notification permission denied. You can enable it later in your browser settings.');
                }}
            }}
            
            setupNotifications();
            </script>
            """
            
            st.components.v1.html(notification_js, height=0)
            st.success("Notification setup initiated! Check your browser for permission prompt.")
    
    def render_offline_indicator(self):
        """Render offline mode indicator and controls"""
        st.markdown("### 📶 Connection Status")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.session_state.offline_mode:
                st.error("🔴 Offline Mode")
                st.caption("Limited functionality available")
            else:
                st.success("🟢 Online")
                st.caption("All features available")
        
        with col2:
            if st.button("🔄 Check Connection"):
                # JavaScript to check connection status
                connection_check_js = """
                <script>
                const isOnline = navigator.onLine;
                window.PWAFunctions.showConnectionStatus(isOnline ? 'online' : 'offline');
                
                if (isOnline) {
                    alert('✅ Connection is active');
                } else {
                    alert('❌ You are offline. Some features may be limited.');
                }
                </script>
                """
                st.components.v1.html(connection_check_js, height=0)
        
        with col3:
            if st.button("📊 Performance Check"):
                # JavaScript to check performance
                performance_js = """
                <script>
                window.PWAFunctions.measurePerformance();
                
                if ('connection' in navigator) {
                    const connection = navigator.connection;
                    const speed = connection.effectiveType;
                    const downlink = connection.downlink;
                    alert(`Connection: ${speed}\\nSpeed: ${downlink} Mbps`);
                } else {
                    alert('Performance monitoring completed. Check console for details.');
                }
                </script>
                """
                st.components.v1.html(performance_js, height=0)
    
    def create_deployment_config(self):
        """Create deployment configuration for Netlify"""
        
        # Netlify configuration
        netlify_config = {
            "build": {
                "command": "pip install -r requirements.txt",
                "publish": "."
            },
            "redirects": [
                {
                    "from": "/*",
                    "to": "/",
                    "status": 200
                }
            ],
            "headers": [
                {
                    "for": "/sw.js",
                    "values": {
                        "Cache-Control": "no-cache"
                    }
                },
                {
                    "for": "/manifest.json",
                    "values": {
                        "Content-Type": "application/manifest+json"
                    }
                },
                {
                    "for": "/static/*",
                    "values": {
                        "Cache-Control": "public, max-age=31536000"
                    }
                }
            ]
        }
        
        return netlify_config
    
    def optimize_for_mobile(self):
        """Apply mobile-specific optimizations"""
        mobile_optimizations = """
        <script>
        // Mobile-specific optimizations
        
        // Prevent zoom on input focus (iOS)
        document.addEventListener('touchstart', function() {
            const viewportMeta = document.querySelector('meta[name="viewport"]');
            if (viewportMeta) {
                viewportMeta.content = 'width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no';
            }
        });
        
        // Optimize scroll performance
        let ticking = false;
        
        function updateScrollPosition() {
            // Throttle scroll events for better performance
            ticking = false;
        }
        
        document.addEventListener('scroll', function() {
            if (!ticking) {
                requestAnimationFrame(updateScrollPosition);
                ticking = true;
            }
        }, { passive: true });
        
        // Lazy load images
        if ('IntersectionObserver' in window) {
            const imageObserver = new IntersectionObserver((entries, observer) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        const img = entry.target;
                        img.src = img.dataset.src;
                        img.classList.remove('lazy');
                        imageObserver.unobserve(img);
                    }
                });
            });
            
            document.querySelectorAll('img[data-src]').forEach(img => {
                imageObserver.observe(img);
            });
        }
        
        // Optimize touch interactions
        document.addEventListener('touchstart', function() {}, { passive: true });
        document.addEventListener('touchmove', function() {}, { passive: true });
        
        // Battery optimization
        if ('getBattery' in navigator) {
            navigator.getBattery().then(function(battery) {
                if (battery.level < 0.2) {
                    console.log('Low battery detected - reducing animations');
                    document.body.classList.add('low-battery');
                }
            });
        }
        </script>
        
        <style>
        /* Mobile optimizations */
        .low-battery * {
            animation-duration: 0.01ms !important;
            transition-duration: 0.01ms !important;
        }
        
        img.lazy {
            opacity: 0;
            transition: opacity 0.3s;
        }
        
        img:not(.lazy) {
            opacity: 1;
        }
        
        /* Improve touch targets */
        @media (hover: none) and (pointer: coarse) {
            button, .stButton > button, a, input, select, textarea {
                min-height: 44px;
                min-width: 44px;
            }
        }
        
        /* Reduce motion for performance */
        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after {
                animation-duration: 0.01ms !important;
                animation-iteration-count: 1 !important;
                transition-duration: 0.01ms !important;
            }
        }
        </style>
        """
        
        st.components.v1.html(mobile_optimizations, height=0)
    
    def render_pwa_settings(self):
        """Render PWA settings and controls"""
        st.markdown("### ⚙️ PWA Settings")
        
        # PWA Status
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Installation Status**")
            if st.session_state.pwa_installed:
                st.success("✅ App is installed")
            else:
                st.warning("📱 Not installed")
                if st.button("Install Now"):
                    self.render_pwa_install_prompt()
        
        with col2:
            st.markdown("**Offline Capability**")
            if st.checkbox("Enable Offline Mode", value=True):
                st.info("💾 Data will be cached locally")
            else:
                st.warning("📶 Requires internet connection")
        
        # Performance Settings
        st.markdown("**Performance Settings**")
        
        col3, col4 = st.columns(2)
        
        with col3:
            reduce_animations = st.checkbox("Reduce Animations", value=False)
            if reduce_animations:
                st.components.v1.html("""
                <style>
                * { animation-duration: 0.1s !important; }
                </style>
                """, height=0)
        
        with col4:
            optimize_images = st.checkbox("Optimize Images", value=True)
            if optimize_images:
                st.caption("Images will be lazy-loaded")

# Global PWA service instance
pwa_service = PWAService()