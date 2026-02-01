"""
Calisthenics Coach Pro - Data Storage Utilities
Handles localStorage persistence and data management
"""

import streamlit as st
import json
from typing import Dict, Any, Optional
from datetime import datetime

class LocalStorageManager:
    """Manages localStorage operations via JavaScript integration"""
    
    def __init__(self):
        self.storage_key_prefix = "calisthenics_coach_"
    
    def save_data(self, key: str, data: Dict[str, Any]) -> None:
        """Save data to localStorage via JavaScript"""
        storage_key = f"{self.storage_key_prefix}{key}"
        data_json = json.dumps(data, default=str)
        
        # Save to session state as backup
        st.session_state[storage_key] = data
        
        # Save to localStorage via JavaScript
        js_code = f"""
        <script>
        try {{
            localStorage.setItem('{storage_key}', '{data_json}');
            console.log('Data saved to localStorage: {key}');
        }} catch (error) {{
            console.error('Failed to save to localStorage:', error);
        }}
        </script>
        """
        st.markdown(js_code, unsafe_allow_html=True)
    
    def load_data(self, key: str) -> Optional[Dict[str, Any]]:
        """Load data from localStorage (fallback to session state)"""
        storage_key = f"{self.storage_key_prefix}{key}"
        
        # Try to load from session state first
        if storage_key in st.session_state:
            return st.session_state[storage_key]
        
        # In a real implementation, this would use JavaScript to read from localStorage
        # For now, we'll use session state as the primary storage
        return None
    
    def delete_data(self, key: str) -> None:
        """Delete data from localStorage"""
        storage_key = f"{self.storage_key_prefix}{key}"
        
        # Remove from session state
        if storage_key in st.session_state:
            del st.session_state[storage_key]
        
        # Remove from localStorage via JavaScript
        js_code = f"""
        <script>
        try {{
            localStorage.removeItem('{storage_key}');
            console.log('Data removed from localStorage: {key}');
        }} catch (error) {{
            console.error('Failed to remove from localStorage:', error);
        }}
        </script>
        """
        st.markdown(js_code, unsafe_allow_html=True)
    
    def clear_all_data(self) -> None:
        """Clear all app data from localStorage"""
        # Clear session state
        keys_to_remove = [key for key in st.session_state.keys() if key.startswith(self.storage_key_prefix)]
        for key in keys_to_remove:
            del st.session_state[key]
        
        # Clear localStorage via JavaScript
        js_code = f"""
        <script>
        try {{
            const keys = Object.keys(localStorage);
            keys.forEach(key => {{
                if (key.startsWith('{self.storage_key_prefix}')) {{
                    localStorage.removeItem(key);
                }}
            }});
            console.log('All app data cleared from localStorage');
        }} catch (error) {{
            console.error('Failed to clear localStorage:', error);
        }}
        </script>
        """
        st.markdown(js_code, unsafe_allow_html=True)

class ProfileStorage:
    """Specialized storage for user profiles"""
    
    def __init__(self):
        self.storage = LocalStorageManager()
        self.profile_key = "user_profile"
        self.settings_key = "app_settings"
        self.workout_history_key = "workout_history"
        self.nutrition_history_key = "nutrition_history"
    
    def save_profile(self, profile_data: Dict[str, Any]) -> None:
        """Save user profile with timestamp"""
        profile_data['updated_at'] = datetime.now().isoformat()
        self.storage.save_data(self.profile_key, profile_data)
    
    def load_profile(self) -> Optional[Dict[str, Any]]:
        """Load user profile"""
        return self.storage.load_data(self.profile_key)
    
    def save_settings(self, settings: Dict[str, Any]) -> None:
        """Save app settings"""
        settings['updated_at'] = datetime.now().isoformat()
        self.storage.save_data(self.settings_key, settings)
    
    def load_settings(self) -> Dict[str, Any]:
        """Load app settings with defaults"""
        default_settings = {
            'theme': 'dark',
            'notifications_enabled': True,
            'sound_enabled': True,
            'auto_save': True,
            'measurement_units': 'metric',
            'language': 'en',
            'privacy_mode': False
        }
        
        saved_settings = self.storage.load_data(self.settings_key)
        if saved_settings:
            default_settings.update(saved_settings)
        
        return default_settings
    
    def save_workout_session(self, workout_data: Dict[str, Any]) -> None:
        """Save a workout session to history"""
        workout_data['timestamp'] = datetime.now().isoformat()
        workout_data['id'] = f"workout_{int(datetime.now().timestamp())}"
        
        # Load existing history
        history = self.load_workout_history()
        history.append(workout_data)
        
        # Keep only last 100 workouts
        if len(history) > 100:
            history = history[-100:]
        
        self.storage.save_data(self.workout_history_key, history)
    
    def load_workout_history(self) -> list:
        """Load workout history"""
        history = self.storage.load_data(self.workout_history_key)
        return history if history else []
    
    def save_nutrition_entry(self, nutrition_data: Dict[str, Any]) -> None:
        """Save a nutrition entry to history"""
        nutrition_data['timestamp'] = datetime.now().isoformat()
        nutrition_data['id'] = f"nutrition_{int(datetime.now().timestamp())}"
        
        # Load existing history
        history = self.load_nutrition_history()
        history.append(nutrition_data)
        
        # Keep only last 30 days of entries
        cutoff_date = datetime.now().timestamp() - (30 * 24 * 60 * 60)
        history = [entry for entry in history if datetime.fromisoformat(entry['timestamp']).timestamp() > cutoff_date]
        
        self.storage.save_data(self.nutrition_history_key, history)
    
    def load_nutrition_history(self) -> list:
        """Load nutrition history"""
        history = self.storage.load_data(self.nutrition_history_key)
        return history if history else []
    
    def export_data(self) -> Dict[str, Any]:
        """Export all user data for backup"""
        return {
            'profile': self.load_profile(),
            'settings': self.load_settings(),
            'workout_history': self.load_workout_history(),
            'nutrition_history': self.load_nutrition_history(),
            'export_timestamp': datetime.now().isoformat()
        }
    
    def import_data(self, data: Dict[str, Any]) -> bool:
        """Import user data from backup"""
        try:
            if 'profile' in data and data['profile']:
                self.save_profile(data['profile'])
            
            if 'settings' in data and data['settings']:
                self.save_settings(data['settings'])
            
            if 'workout_history' in data and data['workout_history']:
                self.storage.save_data(self.workout_history_key, data['workout_history'])
            
            if 'nutrition_history' in data and data['nutrition_history']:
                self.storage.save_data(self.nutrition_history_key, data['nutrition_history'])
            
            return True
        except Exception as e:
            st.error(f"Failed to import data: {str(e)}")
            return False
    
    def clear_all_data(self) -> None:
        """Clear all user data"""
        self.storage.clear_all_data()

class CacheManager:
    """Manages caching for API responses and computed data"""
    
    def __init__(self):
        self.storage = LocalStorageManager()
        self.cache_prefix = "cache_"
    
    def set_cache(self, key: str, data: Any, ttl_minutes: int = 60) -> None:
        """Set cache with TTL"""
        cache_data = {
            'data': data,
            'timestamp': datetime.now().isoformat(),
            'ttl_minutes': ttl_minutes
        }
        self.storage.save_data(f"{self.cache_prefix}{key}", cache_data)
    
    def get_cache(self, key: str) -> Optional[Any]:
        """Get cache if not expired"""
        cache_data = self.storage.load_data(f"{self.cache_prefix}{key}")
        
        if not cache_data:
            return None
        
        # Check if expired
        cache_time = datetime.fromisoformat(cache_data['timestamp'])
        now = datetime.now()
        ttl_seconds = cache_data.get('ttl_minutes', 60) * 60
        
        if (now - cache_time).total_seconds() > ttl_seconds:
            # Cache expired, remove it
            self.storage.delete_data(f"{self.cache_prefix}{key}")
            return None
        
        return cache_data['data']
    
    def clear_cache(self, key: str = None) -> None:
        """Clear specific cache or all cache"""
        if key:
            self.storage.delete_data(f"{self.cache_prefix}{key}")
        else:
            # Clear all cache entries
            if hasattr(st.session_state, 'keys'):
                cache_keys = [k for k in st.session_state.keys() if k.startswith(f"calisthenics_coach_{self.cache_prefix}")]
                for cache_key in cache_keys:
                    del st.session_state[cache_key]

# Global instances
profile_storage = ProfileStorage()
cache_manager = CacheManager()

# Utility functions
def initialize_storage():
    """Initialize storage system"""
    # Add JavaScript for localStorage detection
    st.markdown("""
    <script>
    // Check localStorage availability
    function isLocalStorageAvailable() {
        try {
            const test = 'localStorage_test';
            localStorage.setItem(test, test);
            localStorage.removeItem(test);
            return true;
        } catch (e) {
            return false;
        }
    }
    
    // Store availability in global variable
    window.localStorageAvailable = isLocalStorageAvailable();
    
    if (!window.localStorageAvailable) {
        console.warn('localStorage not available, using session storage fallback');
    }
    
    // Function to sync localStorage with Streamlit
    function syncToStreamlit(key, data) {
        // This would be used to send data back to Streamlit
        // Implementation depends on specific requirements
        console.log('Syncing to Streamlit:', key, data);
    }
    
    console.log('Calisthenics Coach Pro storage initialized');
    </script>
    """, unsafe_allow_html=True)

def backup_to_file(filename: str = None) -> str:
    """Create a backup file of all user data"""
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"calisthenics_coach_backup_{timestamp}.json"
    
    data = profile_storage.export_data()
    return json.dumps(data, indent=2, default=str)

def restore_from_backup(backup_data: str) -> bool:
    """Restore data from backup JSON string"""
    try:
        data = json.loads(backup_data)
        return profile_storage.import_data(data)
    except Exception as e:
        st.error(f"Failed to restore backup: {str(e)}")
        return False