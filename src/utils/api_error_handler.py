"""
Calisthenics Coach Pro - API Error Handler
Comprehensive error handling and fallback systems for all APIs
"""

import streamlit as st
import requests
import time
import json
from typing import Dict, List, Any, Optional, Callable
from functools import wraps
import logging
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class APIErrorHandler:
    """Comprehensive API error handling and fallback system"""
    
    def __init__(self):
        self.retry_config = {
            'max_retries': 3,
            'base_delay': 1,
            'max_delay': 10,
            'backoff_factor': 2
        }
        self.fallback_data = self._load_fallback_data()
        self.api_status = {}
        
    def _load_fallback_data(self) -> Dict[str, Any]:
        """Load fallback data for offline functionality"""
        return {
            'exercises': [
                {
                    'id': 'fallback-1',
                    'name': 'Push-ups',
                    'category': 'push',
                    'equipment': 'none',
                    'difficulty': 'beginner',
                    'instructions': [
                        'Start in plank position with hands shoulder-width apart',
                        'Lower your chest to the ground while keeping core tight',
                        'Push back up to starting position',
                        'Repeat for desired repetitions'
                    ],
                    'sets': 3,
                    'reps': '8-12',
                    'rest_seconds': 60,
                    'gif_url': '/static/images/pushup-fallback.gif',
                    'target_muscles': ['chest', 'shoulders', 'triceps']
                },
                {
                    'id': 'fallback-2',
                    'name': 'Bodyweight Squats',
                    'category': 'legs',
                    'equipment': 'none',
                    'difficulty': 'beginner',
                    'instructions': [
                        'Stand with feet shoulder-width apart',
                        'Lower into squat position, keeping chest up',
                        'Go down until thighs are parallel to ground',
                        'Push through heels to return to standing'
                    ],
                    'sets': 3,
                    'reps': '12-15',
                    'rest_seconds': 60,
                    'gif_url': '/static/images/squat-fallback.gif',
                    'target_muscles': ['quadriceps', 'glutes', 'hamstrings']
                },
                {
                    'id': 'fallback-3',
                    'name': 'Plank',
                    'category': 'core',
                    'equipment': 'none',
                    'difficulty': 'beginner',
                    'instructions': [
                        'Start in push-up position',
                        'Lower to forearms, keeping body straight',
                        'Hold position while breathing normally',
                        'Keep core engaged throughout'
                    ],
                    'sets': 3,
                    'reps': '30-60 seconds',
                    'rest_seconds': 60,
                    'gif_url': '/static/images/plank-fallback.gif',
                    'target_muscles': ['core', 'shoulders', 'back']
                }
            ],
            'nutrition': {
                'rice': {'calories': 130, 'protein': 2.7, 'carbs': 28, 'fat': 0.3},
                'dal': {'calories': 116, 'protein': 9, 'carbs': 20, 'fat': 0.4},
                'roti': {'calories': 71, 'protein': 3, 'carbs': 15, 'fat': 0.4},
                'chicken': {'calories': 165, 'protein': 31, 'carbs': 0, 'fat': 3.6},
                'paneer': {'calories': 265, 'protein': 18, 'carbs': 1.2, 'fat': 20},
                'vegetables': {'calories': 25, 'protein': 1, 'carbs': 5, 'fat': 0.1}
            },
            'workouts': [
                {
                    'id': 'fallback-workout-1',
                    'name': 'Basic Calisthenics Circuit',
                    'duration': 30,
                    'exercises': ['fallback-1', 'fallback-2', 'fallback-3'],
                    'difficulty': 'beginner',
                    'equipment': 'none'
                }
            ]
        }
    
    def with_retry(self, max_retries: Optional[int] = None):
        """Decorator for API calls with retry logic"""
        def decorator(func: Callable):
            @wraps(func)
            def wrapper(*args, **kwargs):
                retries = max_retries or self.retry_config['max_retries']
                delay = self.retry_config['base_delay']
                
                for attempt in range(retries + 1):
                    try:
                        result = func(*args, **kwargs)
                        # Reset API status on success
                        api_name = func.__name__
                        self.api_status[api_name] = {
                            'status': 'healthy',
                            'last_success': datetime.now(),
                            'consecutive_failures': 0
                        }
                        return result
                        
                    except requests.exceptions.RequestException as e:
                        api_name = func.__name__
                        self._update_api_status(api_name, 'error', str(e))
                        
                        if attempt < retries:
                            logger.warning(f"API call failed (attempt {attempt + 1}/{retries + 1}): {e}")
                            time.sleep(min(delay, self.retry_config['max_delay']))
                            delay *= self.retry_config['backoff_factor']
                        else:
                            logger.error(f"API call failed after {retries + 1} attempts: {e}")
                            return self._get_fallback_response(api_name, *args, **kwargs)
                    
                    except Exception as e:
                        api_name = func.__name__
                        self._update_api_status(api_name, 'error', str(e))
                        logger.error(f"Unexpected error in API call: {e}")
                        return self._get_fallback_response(api_name, *args, **kwargs)
                
                return None
            return wrapper
        return decorator
    
    def _update_api_status(self, api_name: str, status: str, error_msg: str = None):
        """Update API status tracking"""
        if api_name not in self.api_status:
            self.api_status[api_name] = {
                'status': 'unknown',
                'last_success': None,
                'consecutive_failures': 0,
                'last_error': None
            }
        
        if status == 'error':
            self.api_status[api_name]['consecutive_failures'] += 1
            self.api_status[api_name]['last_error'] = error_msg
            self.api_status[api_name]['status'] = 'unhealthy'
        else:
            self.api_status[api_name]['consecutive_failures'] = 0
            self.api_status[api_name]['status'] = 'healthy'
            self.api_status[api_name]['last_success'] = datetime.now()
    
    def _get_fallback_response(self, api_name: str, *args, **kwargs) -> Dict[str, Any]:
        """Get fallback response based on API name and parameters"""
        if 'exercise' in api_name.lower():
            return {
                'success': True,
                'data': self.fallback_data['exercises'],
                'source': 'fallback',
                'message': 'Using offline exercise data'
            }
        elif 'nutrition' in api_name.lower():
            return {
                'success': True,
                'data': self.fallback_data['nutrition'],
                'source': 'fallback',
                'message': 'Using offline nutrition data'
            }
        elif 'workout' in api_name.lower():
            return {
                'success': True,
                'data': self.fallback_data['workouts'],
                'source': 'fallback',
                'message': 'Using offline workout data'
            }
        else:
            return {
                'success': False,
                'data': None,
                'source': 'fallback',
                'message': 'No fallback data available'
            }
    
    def check_api_health(self) -> Dict[str, Any]:
        """Check health status of all APIs"""
        health_report = {
            'overall_status': 'healthy',
            'apis': {},
            'recommendations': []
        }
        
        unhealthy_count = 0
        
        for api_name, status in self.api_status.items():
            health_report['apis'][api_name] = {
                'status': status['status'],
                'consecutive_failures': status['consecutive_failures'],
                'last_success': status['last_success'].isoformat() if status['last_success'] else None,
                'last_error': status.get('last_error')
            }
            
            if status['status'] == 'unhealthy':
                unhealthy_count += 1
        
        if unhealthy_count > 0:
            health_report['overall_status'] = 'degraded' if unhealthy_count < len(self.api_status) else 'unhealthy'
            health_report['recommendations'].append('Some APIs are experiencing issues. Fallback data is being used.')
        
        if unhealthy_count == len(self.api_status) and len(self.api_status) > 0:
            health_report['recommendations'].append('All APIs are down. App is running in offline mode.')
        
        return health_report
    
    def render_api_status_dashboard(self):
        """Render API status dashboard in Streamlit"""
        st.markdown("### 🔧 API Health Status")
        
        health_report = self.check_api_health()
        
        # Overall status
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if health_report['overall_status'] == 'healthy':
                st.success("🟢 All Systems Operational")
            elif health_report['overall_status'] == 'degraded':
                st.warning("🟡 Some Issues Detected")
            else:
                st.error("🔴 Multiple Systems Down")
        
        with col2:
            total_apis = len(health_report['apis'])
            healthy_apis = sum(1 for api in health_report['apis'].values() if api['status'] == 'healthy')
            st.metric("API Health", f"{healthy_apis}/{total_apis}", f"{(healthy_apis/total_apis*100):.0f}%" if total_apis > 0 else "N/A")
        
        with col3:
            if st.button("🔄 Refresh Status"):
                st.rerun()
        
        # Individual API status
        if health_report['apis']:
            st.markdown("#### Individual API Status")
            
            for api_name, api_status in health_report['apis'].items():
                with st.expander(f"📡 {api_name.replace('_', ' ').title()}"):
                    col_a, col_b = st.columns(2)
                    
                    with col_a:
                        if api_status['status'] == 'healthy':
                            st.success("✅ Healthy")
                        else:
                            st.error("❌ Unhealthy")
                        
                        st.write(f"**Consecutive Failures:** {api_status['consecutive_failures']}")
                    
                    with col_b:
                        if api_status['last_success']:
                            last_success = datetime.fromisoformat(api_status['last_success'])
                            st.write(f"**Last Success:** {last_success.strftime('%Y-%m-%d %H:%M:%S')}")
                        else:
                            st.write("**Last Success:** Never")
                        
                        if api_status['last_error']:
                            st.write(f"**Last Error:** {api_status['last_error'][:100]}...")
        
        # Recommendations
        if health_report['recommendations']:
            st.markdown("#### 💡 Recommendations")
            for rec in health_report['recommendations']:
                st.info(rec)
    
    def safe_api_call(self, func: Callable, *args, **kwargs) -> Dict[str, Any]:
        """Make a safe API call with comprehensive error handling"""
        try:
            # Add timeout to prevent hanging
            if 'timeout' not in kwargs:
                kwargs['timeout'] = 10
            
            result = func(*args, **kwargs)
            return {
                'success': True,
                'data': result,
                'source': 'api',
                'message': 'API call successful'
            }
            
        except requests.exceptions.Timeout:
            logger.warning("API call timed out")
            return {
                'success': False,
                'data': None,
                'source': 'error',
                'message': 'Request timed out. Please check your connection.'
            }
            
        except requests.exceptions.ConnectionError:
            logger.warning("Connection error")
            return {
                'success': False,
                'data': None,
                'source': 'error',
                'message': 'Unable to connect to server. Check your internet connection.'
            }
            
        except requests.exceptions.HTTPError as e:
            logger.warning(f"HTTP error: {e}")
            return {
                'success': False,
                'data': None,
                'source': 'error',
                'message': f'Server error: {e.response.status_code}'
            }
            
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return {
                'success': False,
                'data': None,
                'source': 'error',
                'message': 'An unexpected error occurred'
            }
    
    def render_error_boundary(self, error_message: str, fallback_action: Callable = None):
        """Render error boundary with fallback options"""
        st.error(f"⚠️ {error_message}")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🔄 Retry", key=f"retry_{hash(error_message)}"):
                st.rerun()
        
        with col2:
            if st.button("📶 Check Connection", key=f"connection_{hash(error_message)}"):
                # JavaScript to check connection
                st.components.v1.html("""
                <script>
                if (navigator.onLine) {
                    alert('✅ You are connected to the internet');
                } else {
                    alert('❌ You appear to be offline');
                }
                </script>
                """, height=0)
        
        with col3:
            if fallback_action and st.button("🔧 Use Offline Mode", key=f"offline_{hash(error_message)}"):
                fallback_action()
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics for the app"""
        return {
            'api_health': self.check_api_health(),
            'cache_status': self._get_cache_status(),
            'offline_capability': self._check_offline_capability()
        }
    
    def _get_cache_status(self) -> Dict[str, Any]:
        """Check cache status"""
        # This would integrate with browser cache API
        return {
            'cache_size': 'Unknown',
            'last_updated': datetime.now().isoformat(),
            'items_cached': len(self.fallback_data)
        }
    
    def _check_offline_capability(self) -> Dict[str, Any]:
        """Check offline capability status"""
        return {
            'service_worker_active': True,  # Would check actual SW status
            'fallback_data_available': bool(self.fallback_data),
            'offline_features': [
                'Exercise database',
                'Nutrition data',
                'Workout routines',
                'Progress tracking'
            ]
        }

# Global error handler instance
api_error_handler = APIErrorHandler()