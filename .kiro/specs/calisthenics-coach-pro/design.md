# Calisthenics Coach Pro - Design Document

## Overview

Calisthenics Coach Pro is a sophisticated Progressive Web App that combines AI-powered fitness coaching with real-time form analysis and nutrition optimization. The app is specifically designed for VIT hostel students, integrating with their fixed schedules and mess meal constraints while providing a premium fitness experience comparable to high-end personal training apps.

The app features a dark, F1-inspired theme with glassmorphism design elements, comprehensive API integrations for exercise and nutrition data, MediaPipe pose detection for form checking, and extensive gamification to maintain user engagement.

## Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (Streamlit PWA)                 │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────┐│
│  │ Profile     │ │ Dashboard   │ │ Workout     │ │ Form    ││
│  │ Setup       │ │ Timeline    │ │ Generator   │ │ Checker ││
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────┘│
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────┐│
│  │ Nutrition   │ │ Progress    │ │ Gamification│ │ PWA     ││
│  │ Optimizer   │ │ Analytics   │ │ Engine      │ │ Shell   ││
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────┘│
├─────────────────────────────────────────────────────────────┤
│                    API Integration Layer                    │
├─────────────────────────────────────────────────────────────┤
│ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────┐│
│ │ ExerciseDB  │ │ Ninja APIs  │ │ Wger API    │ │ USDA    ││
│ │ API         │ │ (Exercise & │ │             │ │ FoodData││
│ │             │ │ Nutrition)  │ │             │ │ API     ││
│ └─────────────┘ └─────────────┘ └─────────────┘ └─────────┘│
├─────────────────────────────────────────────────────────────┤
│                    ML/AI Processing Layer                   │
├─────────────────────────────────────────────────────────────┤
│ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────┐│
│ │ MediaPipe   │ │ EasyOCR     │ │ Workout AI  │ │ Nutrition││
│ │ Pose        │ │ Text        │ │ Algorithm   │ │ AI      ││
│ │ Detection   │ │ Extraction  │ │             │ │ Optimizer││
│ └─────────────┘ └─────────────┘ └─────────────┘ └─────────┘│
├─────────────────────────────────────────────────────────────┤
│                    Data Storage Layer                       │
├─────────────────────────────────────────────────────────────┤
│ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────┐│
│ │ Browser     │ │ Session     │ │ JSON Cache  │ │ Indian  ││
│ │ localStorage│ │ State       │ │ (API Data)  │ │ Food DB ││
│ └─────────────┘ └─────────────┘ └─────────────┘ └─────────┘│
└─────────────────────────────────────────────────────────────┘
```

### Data Flow Architecture

1. **User Input Flow**: Profile Setup → API Queries → Data Processing → Visualization
2. **Workout Generation Flow**: Equipment + Experience → API Aggregation → AI Filtering → Exercise Selection
3. **Nutrition Flow**: OCR Photo → Text Extraction → API Lookup → Macro Calculation → Optimization
4. **Form Checking Flow**: Webcam → MediaPipe → Pose Analysis → Feedback Generation
5. **Gamification Flow**: User Actions → Progress Tracking → Badge System → Social Features

## Components and Interfaces

### 1. Profile System Component

**Purpose**: Handle user onboarding and profile management

**Key Features**:
- Wizard-style multi-step onboarding
- Pre-filled VIT student defaults (age: 20, height: 5'11", weight: 85kg)
- Schedule integration (gym times, mess times)
- Equipment selection with visual icons
- Dietary preferences and restrictions

**Interface Design**:
```python
class ProfileSystem:
    def render_onboarding_wizard():
        # Step 1: Basic Info (age, height, weight, goal, experience)
        # Step 2: Schedule Setup (gym times, mess times)
        # Step 3: Equipment Selection (multi-select with icons)
        # Step 4: Dietary Preferences (veg toggle, allergies)
        pass
    
    def save_profile_to_storage():
        # Save to localStorage for PWA persistence
        pass
    
    def load_existing_profile():
        # Load from localStorage if exists
        pass
```

### 2. Dashboard Timeline Component

**Purpose**: Interactive 24-hour schedule visualization

**Key Features**:
- Horizontal scrollable Plotly timeline
- Meal blocks with nutrition pie charts
- Workout blocks with exercise previews
- Color-coded optimization status
- Click interactions for detailed views

**Interface Design**:
```python
class TimelineDashboard:
    def render_timeline_chart():
        # Plotly horizontal timeline with meal/workout blocks
        pass
    
    def handle_meal_click(meal_id):
        # Show nutrition breakdown popup
        pass
    
    def update_timeline_colors():
        # Green=optimized, Yellow=adjust, Red=deficit
        pass
```

### 3. Workout Generator Component

**Purpose**: AI-powered exercise routine creation

**Key Features**:
- Multi-API exercise database querying
- Equipment-based filtering
- Experience level adaptation
- Progression tree visualization
- Muscle activation heatmaps

**API Integration Strategy**:
- **Primary**: ExerciseDB API (comprehensive exercise database)
- **Secondary**: Ninja Exercises API (additional exercise variations)
- **Tertiary**: Wger API (open-source fitness data)
- **Fallback**: Local JSON cache with 200+ calisthenics exercises

**Interface Design**:
```python
class WorkoutGenerator:
    def query_exercise_apis(equipment, experience, target_muscles):
        # Aggregate data from multiple APIs
        pass
    
    def generate_routine(duration=45):
        # Create 4-6 exercise routine with warmup/cooldown
        pass
    
    def render_progression_tree():
        # Plotly Sankey diagram for exercise progressions
        pass
    
    def render_muscle_heatmap():
        # Visual muscle activation coverage
        pass
```

### 4. Form Checker Component

**Purpose**: Real-time pose analysis and feedback

**Key Features**:
- MediaPipe pose detection integration
- Exercise-specific form templates
- Real-time scoring (0-100)
- Voice feedback system
- Historical form tracking

**MediaPipe Integration**:
```python
class FormChecker:
    def initialize_mediapipe():
        # Setup MediaPipe Pose model
        pass
    
    def analyze_pose_landmarks(frame):
        # Extract pose keypoints and calculate form score
        pass
    
    def provide_voice_feedback(form_score, exercise_type):
        # "Perfect!", "Go deeper!", "Elbow flare!"
        pass
    
    def track_good_reps():
        # Count valid repetitions based on form score
        pass
```

### 5. Nutrition Optimizer Component

**Purpose**: OCR-based mess meal analysis and optimization

**Key Features**:
- EasyOCR text extraction from mess photos
- Multi-API nutrition data lookup
- Indian food database integration
- Macro optimization algorithms
- Meal timing recommendations

**OCR and Nutrition Pipeline**:
```python
class NutritionOptimizer:
    def extract_text_from_photo(image):
        # EasyOCR text extraction
        pass
    
    def query_nutrition_apis(food_items):
        # Indian Nutrition API, Ninja Nutrition API, USDA FoodData
        pass
    
    def optimize_meal_combinations():
        # AI-powered meal optimization for macro targets
        pass
    
    def generate_meal_suggestions():
        # "Trade rice for extra dal (+15g protein)"
        pass
```

### 6. Gamification Engine Component

**Purpose**: Progress tracking, badges, and social features

**Key Features**:
- Streak tracking with flame calendar
- Badge system (30+ achievements)
- PR radar charts
- VIT leaderboard integration
- Social sharing capabilities

**Gamification System**:
```python
class GamificationEngine:
    def track_daily_streak():
        # GitHub-style heatmap calendar
        pass
    
    def award_badges(achievement_type):
        # 30-day consistency, first muscle-up, etc.
        pass
    
    def update_leaderboard():
        # Anonymous VIT student rankings
        pass
    
    def generate_share_cards():
        # Instagram-ready workout achievement cards
        pass
```

## Data Models

### User Profile Model
```python
@dataclass
class UserProfile:
    user_id: str
    age: int = 20
    height: str = "5'11\""
    weight: float = 85.0
    goal: str = "muscle_gain"  # muscle_gain, recomp, strength
    experience: str = "beginner"  # beginner, intermediate, advanced
    gym_schedule: Dict[str, str]  # {"monday": "18:00-19:00", ...}
    mess_times: Dict[str, str]  # {"breakfast": "08:00", ...}
    equipment: List[str]  # ["pull_up_bar", "resistance_bands", ...]
    dietary_prefs: Dict[str, Any]  # {"vegetarian": True, "allergies": [...]}
    created_at: datetime
    last_active: datetime
```

### Workout Model
```python
@dataclass
class Workout:
    workout_id: str
    user_id: str
    date: datetime
    exercises: List[Exercise]
    duration_minutes: int
    difficulty_level: str
    equipment_used: List[str]
    muscle_groups: List[str]
    completion_status: str  # planned, in_progress, completed
    form_scores: Dict[str, float]  # exercise_id -> average_form_score
```

### Exercise Model
```python
@dataclass
class Exercise:
    exercise_id: str
    name: str
    category: str  # push, pull, legs, core
    equipment: List[str]
    difficulty: str
    instructions: List[str]
    gif_url: str
    target_muscles: List[str]
    sets: int
    reps: Union[int, str]  # can be "max" for AMRAP
    rest_seconds: int
    progression_from: Optional[str]  # previous exercise in progression
    progression_to: Optional[str]  # next exercise in progression
```

### Nutrition Model
```python
@dataclass
class NutritionEntry:
    entry_id: str
    user_id: str
    date: datetime
    meal_type: str  # breakfast, lunch, dinner, snack
    food_items: List[FoodItem]
    total_calories: float
    total_protein: float
    total_carbs: float
    total_fat: float
    meal_timing: datetime
    optimization_score: float  # 0-100
```

### Gamification Model
```python
@dataclass
class UserProgress:
    user_id: str
    current_streak: int
    longest_streak: int
    total_workouts: int
    badges_earned: List[Badge]
    personal_records: Dict[str, Any]  # exercise -> max_reps/time
    weekly_adherence: Dict[str, float]  # week -> adherence_percentage
    leaderboard_rank: Optional[int]
```

## Error Handling

### API Error Handling Strategy

1. **Graceful Degradation**: If primary APIs fail, fall back to cached data
2. **Retry Logic**: Implement exponential backoff for temporary failures
3. **User Feedback**: Clear error messages with suggested actions
4. **Offline Mode**: Core functionality available without internet

```python
class APIErrorHandler:
    def handle_api_failure(api_name, error_type):
        if error_type == "rate_limit":
            # Switch to alternative API or use cache
            pass
        elif error_type == "network_error":
            # Retry with exponential backoff
            pass
        elif error_type == "service_unavailable":
            # Use local fallback data
            pass
```

### MediaPipe Error Handling

1. **Camera Access**: Handle permission denials gracefully
2. **Performance**: Degrade quality if device struggles
3. **Lighting**: Provide feedback for poor lighting conditions

### OCR Error Handling

1. **Image Quality**: Guide users to take better photos
2. **Text Recognition**: Allow manual correction of OCR results
3. **Language Support**: Handle mixed English/Hindi text

## Testing Strategy

### Unit Testing
- Individual component functionality
- API integration mocking
- Data model validation
- Calculation accuracy (form scores, nutrition macros)

### Integration Testing
- End-to-end user flows
- API failure scenarios
- Cross-browser compatibility
- PWA installation process

### Performance Testing
- MediaPipe real-time processing
- Large dataset handling (exercise databases)
- Mobile device performance
- Offline functionality

### User Experience Testing
- VIT student beta testing group
- Accessibility compliance (WCAG 2.1)
- Mobile responsiveness across devices
- PWA functionality on various platforms

## Security Considerations

### Data Privacy
- No personal data sent to external APIs
- Local storage encryption for sensitive data
- Anonymous leaderboard participation
- GDPR compliance for EU users

### API Security
- Secure API key management using st.secrets
- Rate limiting implementation
- Input validation for all user data
- XSS prevention in user-generated content

### Camera/Microphone Access
- Clear permission requests
- Local processing only (no video upload)
- User control over data retention
- Secure MediaPipe implementation

## Performance Optimization

### Frontend Optimization
- Lazy loading for heavy components
- Image optimization and caching
- Efficient state management
- Minimal bundle size for PWA

### API Optimization
- Intelligent caching strategies
- Batch API requests where possible
- Background data prefetching
- Compression for large responses

### Mobile Optimization
- Touch-friendly interface design
- Optimized for various screen sizes
- Efficient battery usage
- Smooth animations with CSS transforms

This design provides a comprehensive foundation for building a premium-quality calisthenics coaching app that rivals expensive personal training services while being specifically tailored for VIT hostel student needs.