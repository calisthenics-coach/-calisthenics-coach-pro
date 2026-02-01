# 🏋️ Calisthenics Coach Pro

A comprehensive Progressive Web App designed specifically for VIT hostel students to optimize their calisthenics training and nutrition within the constraints of hostel life.

## 🚀 Features

- **AI-Powered Workout Generation**: Custom routines based on available equipment and experience level
- **Real-Time Form Checking**: MediaPipe-powered pose analysis with voice feedback
- **Nutrition Optimization**: OCR-based mess menu analysis with macro tracking
- **Interactive Timeline**: 24-hour schedule visualization with meal and workout blocks
- **Gamification**: Streaks, badges, leaderboards, and progress tracking
- **PWA Support**: Offline functionality, push notifications, and mobile-first design
- **F1-Inspired Dark Theme**: Glassmorphism design with neon accents

## 🛠️ Tech Stack

- **Frontend**: Streamlit with custom CSS/JS
- **Computer Vision**: MediaPipe, OpenCV
- **OCR**: EasyOCR
- **Visualization**: Plotly
- **APIs**: ExerciseDB, Ninja APIs, USDA FoodData, Wger
- **PWA**: Service Worker, Web App Manifest
- **Storage**: Browser localStorage, IndexedDB

## 📁 Project Structure

```
calisthenics-coach-pro/
├── app.py                    # Main Streamlit application
├── requirements.txt          # Python dependencies
├── manifest.json            # PWA manifest
├── sw.js                    # Service worker
├── src/                     # Source code modules
│   ├── components/          # Reusable UI components
│   ├── services/           # Business logic services
│   ├── utils/              # Utility functions
│   └── data/               # Data models and storage
├── static/                  # Static assets
│   ├── css/                # Custom stylesheets
│   ├── js/                 # JavaScript files
│   └── images/             # Image assets
├── config/                  # Configuration files
├── .streamlit/             # Streamlit configuration
└── README.md               # This file
```

## 🚀 Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd calisthenics-coach-pro
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API keys**
   ```bash
   cp .streamlit/secrets.toml.example .streamlit/secrets.toml
   # Edit secrets.toml with your API keys
   ```

4. **Run the application**
   ```bash
   streamlit run app.py
   ```

5. **Access the app**
   - Open http://localhost:8501 in your browser
   - For PWA features, use Chrome/Edge and install the app

## 🔧 Configuration

### API Keys Required

- **ExerciseDB**: Exercise database and GIFs
- **Ninja APIs**: Exercise and nutrition data
- **USDA FoodData**: Comprehensive nutrition database
- **Wger**: Open-source fitness data

### Feature Flags

Enable/disable features in `.streamlit/secrets.toml`:
- `ENABLE_FORM_CHECKER`: MediaPipe pose analysis
- `ENABLE_OCR`: Mess menu photo analysis
- `ENABLE_LEADERBOARD`: VIT student rankings
- `ENABLE_NOTIFICATIONS`: Push notifications

## 📱 PWA Installation

1. Open the app in Chrome/Edge
2. Click the install button in the address bar
3. Or use "Add to Home Screen" from the menu
4. The app will work offline with cached data

## 🎯 VIT Hostel Optimizations

- **Mess Timing Integration**: Fixed breakfast, lunch, dinner slots
- **Equipment Constraints**: Bodyweight and minimal equipment focus
- **Hostel Lifestyle**: Weekend alternatives, noise restrictions
- **Indian Food Database**: Comprehensive nutrition data for local meals

## 🏗️ Development

### Adding New Components

1. Create component in `src/components/`
2. Add business logic in `src/services/`
3. Update main app in `app.py`
4. Add tests if needed

### API Integration

1. Add endpoint configuration in `config/settings.py`
2. Create service class in `src/services/`
3. Handle errors and caching
4. Add fallback data

### PWA Features

1. Update `manifest.json` for new features
2. Modify `sw.js` for caching strategies
3. Add offline functionality in `static/js/app.js`
4. Test across devices and browsers

## 🧪 Testing

```bash
# Run basic functionality test
streamlit run app.py

# Test PWA features
# Use Chrome DevTools > Application > Service Workers
# Test offline functionality by disabling network

# Test on mobile
# Use Chrome DevTools > Device Toolbar
# Or deploy and test on actual devices
```

## 🚀 Deployment

### Streamlit Cloud
1. Push to GitHub
2. Connect to Streamlit Cloud
3. Add secrets in dashboard
4. Deploy automatically

### Netlify (Static)
1. Build static version if needed
2. Configure redirects for PWA
3. Add environment variables
4. Deploy with continuous integration

## 📊 Performance

- **Lighthouse Score**: Target 90+ for PWA
- **Mobile First**: Optimized for mobile devices
- **Offline Support**: Core features work without internet
- **Fast Loading**: Efficient caching and lazy loading

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes with tests
4. Submit pull request
5. Follow code style guidelines

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- VIT University for inspiration
- MediaPipe team for pose detection
- Streamlit team for the framework
- Exercise and nutrition API providers

---

Built with ❤️ for VIT hostel students by the Calisthenics Coach Pro team.