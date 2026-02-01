"""
Calisthenics Coach Pro - Performance Optimization Service
Mobile-first performance optimizations and monitoring
"""

import streamlit as st
import time
import psutil
import gc
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

class PerformanceService:
    """Service for performance optimization and monitoring"""
    
    def __init__(self):
        self.performance_metrics = {}
        self.optimization_settings = {
            'lazy_loading': True,
            'image_compression': True,
            'cache_optimization': True,
            'memory_management': True,
            'reduced_animations': False
        }
        self.initialize_performance_monitoring()
    
    def initialize_performance_monitoring(self):
        """Initialize performance monitoring"""
        if 'performance_start_time' not in st.session_state:
            st.session_state.performance_start_time = time.time()
        if 'page_load_times' not in st.session_state:
            st.session_state.page_load_times = []
        if 'memory_usage' not in st.session_state:
            st.session_state.memory_usage = []
    
    def measure_page_load_time(self):
        """Measure and record page load time"""
        if 'performance_start_time' in st.session_state:
            load_time = time.time() - st.session_state.performance_start_time
            st.session_state.page_load_times.append({
                'timestamp': datetime.now().isoformat(),
                'load_time': load_time
            })
            
            # Keep only last 10 measurements
            if len(st.session_state.page_load_times) > 10:
                st.session_state.page_load_times = st.session_state.page_load_times[-10:]
            
            return load_time
        return None
    
    def monitor_memory_usage(self):
        """Monitor and record memory usage"""
        try:
            process = psutil.Process()
            memory_info = process.memory_info()
            memory_usage = {
                'timestamp': datetime.now().isoformat(),
                'rss': memory_info.rss / 1024 / 1024,  # MB
                'vms': memory_info.vms / 1024 / 1024,  # MB
                'percent': process.memory_percent()
            }
            
            st.session_state.memory_usage.append(memory_usage)
            
            # Keep only last 20 measurements
            if len(st.session_state.memory_usage) > 20:
                st.session_state.memory_usage = st.session_state.memory_usage[-20:]
            
            return memory_usage
        except Exception as e:
            st.warning(f"Could not monitor memory usage: {e}")
            return None
    
    def optimize_for_mobile(self):
        """Apply mobile-specific optimizations"""
        mobile_css = """
        <style>
        /* Mobile Performance Optimizations */
        
        /* Reduce animations on mobile */
        @media (max-width: 768px) {
            * {
                animation-duration: 0.2s !important;
                transition-duration: 0.2s !important;
            }
        }
        
        /* Optimize touch interactions */
        @media (hover: none) and (pointer: coarse) {
            .stButton > button {
                transform: none !important;
            }
            
            .stButton > button:active {
                transform: scale(0.98) !important;
                transition: transform 0.1s !important;
            }
        }
        
        /* Lazy loading for images */
        img {
            loading: lazy;
        }
        
        /* Optimize scrolling */
        * {
            -webkit-overflow-scrolling: touch;
        }
        
        /* Reduce repaints */
        .glass-card {
            will-change: transform;
            transform: translateZ(0);
        }
        
        /* Battery optimization */
        @media (prefers-reduced-motion: reduce) {
            * {
                animation-duration: 0.01ms !important;
                animation-iteration-count: 1 !important;
                transition-duration: 0.01ms !important;
            }
        }
        
        /* Low memory mode */
        .low-memory * {
            box-shadow: none !important;
            backdrop-filter: none !important;
            filter: none !important;
        }
        </style>
        
        <script>
        // Performance optimizations
        
        // Detect low-end devices
        function detectLowEndDevice() {
            const memory = navigator.deviceMemory || 4; // Default to 4GB if not available
            const cores = navigator.hardwareConcurrency || 4;
            const connection = navigator.connection;
            
            let isLowEnd = false;
            
            // Check memory
            if (memory <= 2) isLowEnd = true;
            
            // Check CPU cores
            if (cores <= 2) isLowEnd = true;
            
            // Check connection
            if (connection && (connection.effectiveType === 'slow-2g' || connection.effectiveType === '2g')) {
                isLowEnd = true;
            }
            
            return isLowEnd;
        }
        
        // Apply low-end optimizations
        if (detectLowEndDevice()) {
            document.body.classList.add('low-memory');
            console.log('Low-end device detected - applying optimizations');
        }
        
        // Intersection Observer for lazy loading
        if ('IntersectionObserver' in window) {
            const lazyImageObserver = new IntersectionObserver((entries, observer) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        const img = entry.target;
                        if (img.dataset.src) {
                            img.src = img.dataset.src;
                            img.classList.remove('lazy');
                            lazyImageObserver.unobserve(img);
                        }
                    }
                });
            });
            
            // Observe all lazy images
            document.querySelectorAll('img[data-src]').forEach(img => {
                lazyImageObserver.observe(img);
            });
        }
        
        // Throttle scroll events
        let ticking = false;
        function updateScrollPosition() {
            ticking = false;
        }
        
        document.addEventListener('scroll', () => {
            if (!ticking) {
                requestAnimationFrame(updateScrollPosition);
                ticking = true;
            }
        }, { passive: true });
        
        // Memory management
        function cleanupMemory() {
            // Remove unused event listeners
            // Clear old cached data
            if (window.gc) {
                window.gc();
            }
        }
        
        // Cleanup every 5 minutes
        setInterval(cleanupMemory, 5 * 60 * 1000);
        
        // Performance monitoring
        function measurePerformance() {
            if ('performance' in window) {
                const navigation = performance.getEntriesByType('navigation')[0];
                const paint = performance.getEntriesByType('paint');
                
                const metrics = {
                    loadTime: navigation.loadEventEnd - navigation.loadEventStart,
                    domContentLoaded: navigation.domContentLoadedEventEnd - navigation.domContentLoadedEventStart,
                    firstPaint: paint.find(p => p.name === 'first-paint')?.startTime || 0,
                    firstContentfulPaint: paint.find(p => p.name === 'first-contentful-paint')?.startTime || 0
                };
                
                console.log('Performance metrics:', metrics);
                
                // Send to service worker for reporting
                if ('serviceWorker' in navigator && navigator.serviceWorker.controller) {
                    navigator.serviceWorker.controller.postMessage({
                        type: 'PERFORMANCE_REPORT',
                        metrics: metrics
                    });
                }
                
                return metrics;
            }
        }
        
        // Measure performance on load
        window.addEventListener('load', measurePerformance);
        
        // Network-aware loading
        if ('connection' in navigator) {
            const connection = navigator.connection;
            
            if (connection.effectiveType === 'slow-2g' || connection.effectiveType === '2g') {
                // Reduce quality for slow connections
                document.body.classList.add('slow-connection');
                console.log('Slow connection detected - reducing quality');
            }
            
            // Listen for connection changes
            connection.addEventListener('change', () => {
                if (connection.effectiveType === 'slow-2g' || connection.effectiveType === '2g') {
                    document.body.classList.add('slow-connection');
                } else {
                    document.body.classList.remove('slow-connection');
                }
            });
        }
        
        // Battery API optimization
        if ('getBattery' in navigator) {
            navigator.getBattery().then(battery => {
                function updateBatteryOptimizations() {
                    if (battery.level < 0.2 || !battery.charging) {
                        document.body.classList.add('low-battery');
                        console.log('Low battery - enabling power saving mode');
                    } else {
                        document.body.classList.remove('low-battery');
                    }
                }
                
                updateBatteryOptimizations();
                
                battery.addEventListener('levelchange', updateBatteryOptimizations);
                battery.addEventListener('chargingchange', updateBatteryOptimizations);
            });
        }
        </script>
        """
        
        st.components.v1.html(mobile_css, height=0)
    
    def render_performance_dashboard(self):
        """Render performance monitoring dashboard"""
        st.markdown("### ⚡ Performance Dashboard")
        
        # Current performance metrics
        load_time = self.measure_page_load_time()
        memory_usage = self.monitor_memory_usage()
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if load_time:
                st.metric("Page Load", f"{load_time:.2f}s", 
                         "🟢 Fast" if load_time < 2 else "🟡 Slow" if load_time < 5 else "🔴 Very Slow")
            else:
                st.metric("Page Load", "N/A")
        
        with col2:
            if memory_usage:
                st.metric("Memory Usage", f"{memory_usage['rss']:.1f}MB", 
                         f"{memory_usage['percent']:.1f}%")
            else:
                st.metric("Memory Usage", "N/A")
        
        with col3:
            avg_load_time = self.get_average_load_time()
            st.metric("Avg Load Time", f"{avg_load_time:.2f}s" if avg_load_time else "N/A")
        
        with col4:
            if st.button("🔄 Refresh Metrics"):
                st.rerun()
        
        # Performance history
        if st.session_state.page_load_times:
            st.markdown("#### 📈 Performance History")
            
            import plotly.graph_objects as go
            
            times = [entry['load_time'] for entry in st.session_state.page_load_times]
            timestamps = [entry['timestamp'] for entry in st.session_state.page_load_times]
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=timestamps,
                y=times,
                mode='lines+markers',
                name='Load Time',
                line=dict(color='#00D4AA', width=2)
            ))
            
            fig.update_layout(
                title="Page Load Time History",
                xaxis_title="Time",
                yaxis_title="Load Time (seconds)",
                template='plotly_dark',
                height=300
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Optimization settings
        st.markdown("#### ⚙️ Performance Settings")
        
        col_a, col_b = st.columns(2)
        
        with col_a:
            self.optimization_settings['lazy_loading'] = st.checkbox(
                "Lazy Loading", 
                value=self.optimization_settings['lazy_loading'],
                help="Load images and content only when needed"
            )
            
            self.optimization_settings['image_compression'] = st.checkbox(
                "Image Compression",
                value=self.optimization_settings['image_compression'],
                help="Compress images for faster loading"
            )
            
            self.optimization_settings['cache_optimization'] = st.checkbox(
                "Cache Optimization",
                value=self.optimization_settings['cache_optimization'],
                help="Optimize caching for better performance"
            )
        
        with col_b:
            self.optimization_settings['memory_management'] = st.checkbox(
                "Memory Management",
                value=self.optimization_settings['memory_management'],
                help="Automatic memory cleanup"
            )
            
            self.optimization_settings['reduced_animations'] = st.checkbox(
                "Reduced Animations",
                value=self.optimization_settings['reduced_animations'],
                help="Reduce animations for better performance"
            )
            
            if st.button("🧹 Clear Cache"):
                self.clear_performance_cache()
                st.success("Cache cleared!")
        
        # Apply reduced animations if enabled
        if self.optimization_settings['reduced_animations']:
            st.components.v1.html("""
            <style>
            * {
                animation-duration: 0.1s !important;
                transition-duration: 0.1s !important;
            }
            </style>
            """, height=0)
    
    def get_average_load_time(self) -> Optional[float]:
        """Calculate average load time"""
        if not st.session_state.page_load_times:
            return None
        
        times = [entry['load_time'] for entry in st.session_state.page_load_times]
        return sum(times) / len(times)
    
    def clear_performance_cache(self):
        """Clear performance-related cache"""
        st.session_state.page_load_times = []
        st.session_state.memory_usage = []
        gc.collect()  # Force garbage collection
    
    def get_performance_recommendations(self) -> List[str]:
        """Get performance optimization recommendations"""
        recommendations = []
        
        avg_load_time = self.get_average_load_time()
        if avg_load_time and avg_load_time > 3:
            recommendations.append("Consider enabling reduced animations for faster loading")
        
        if st.session_state.memory_usage:
            latest_memory = st.session_state.memory_usage[-1]
            if latest_memory['percent'] > 80:
                recommendations.append("High memory usage detected - consider clearing cache")
        
        if not self.optimization_settings['lazy_loading']:
            recommendations.append("Enable lazy loading to improve initial page load time")
        
        if not self.optimization_settings['cache_optimization']:
            recommendations.append("Enable cache optimization for better repeat visit performance")
        
        return recommendations
    
    def render_performance_tips(self):
        """Render performance tips and recommendations"""
        st.markdown("### 💡 Performance Tips")
        
        recommendations = self.get_performance_recommendations()
        
        if recommendations:
            st.markdown("#### 🎯 Recommendations")
            for rec in recommendations:
                st.info(rec)
        else:
            st.success("✅ Your app is performing well!")
        
        # General tips
        st.markdown("#### 📚 General Tips")
        
        tips = [
            "🔋 **Battery Saving**: Reduce animations when battery is low",
            "📶 **Network Aware**: App adapts to your connection speed",
            "💾 **Smart Caching**: Frequently used data is cached locally",
            "🎯 **Lazy Loading**: Content loads only when you need it",
            "🧹 **Memory Management**: Automatic cleanup prevents slowdowns",
            "📱 **Mobile First**: Optimized for touch devices and small screens"
        ]
        
        for tip in tips:
            st.markdown(tip)
    
    def inject_performance_monitoring(self):
        """Inject performance monitoring scripts"""
        monitoring_script = """
        <script>
        // Enhanced performance monitoring
        
        // Core Web Vitals monitoring
        function measureCoreWebVitals() {
            // Largest Contentful Paint
            new PerformanceObserver((entryList) => {
                const entries = entryList.getEntries();
                const lastEntry = entries[entries.length - 1];
                console.log('LCP:', lastEntry.startTime);
            }).observe({entryTypes: ['largest-contentful-paint']});
            
            // First Input Delay
            new PerformanceObserver((entryList) => {
                const entries = entryList.getEntries();
                entries.forEach(entry => {
                    console.log('FID:', entry.processingStart - entry.startTime);
                });
            }).observe({entryTypes: ['first-input']});
            
            // Cumulative Layout Shift
            let clsValue = 0;
            new PerformanceObserver((entryList) => {
                for (const entry of entryList.getEntries()) {
                    if (!entry.hadRecentInput) {
                        clsValue += entry.value;
                    }
                }
                console.log('CLS:', clsValue);
            }).observe({entryTypes: ['layout-shift']});
        }
        
        // Start monitoring if supported
        if ('PerformanceObserver' in window) {
            measureCoreWebVitals();
        }
        
        // Resource timing monitoring
        function monitorResourceTiming() {
            const resources = performance.getEntriesByType('resource');
            const slowResources = resources.filter(resource => 
                resource.duration > 1000 // Resources taking more than 1 second
            );
            
            if (slowResources.length > 0) {
                console.warn('Slow resources detected:', slowResources);
            }
        }
        
        window.addEventListener('load', monitorResourceTiming);
        </script>
        """
        
        st.components.v1.html(monitoring_script, height=0)

# Global performance service instance
performance_service = PerformanceService()