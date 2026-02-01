# Calisthenics Coach Pro - Test Suite

## Overview

Comprehensive test suite for Calisthenics Coach Pro, covering unit tests, integration tests, performance tests, and accessibility compliance.

## Test Structure

```
tests/
├── __init__.py                     # Test package initialization
├── conftest.py                     # Pytest configuration and fixtures
├── test_runner.py                  # Test runner and automation
├── README.md                       # This documentation
├── test_profile_system.py          # Profile system unit tests
├── test_nutrition_system.py        # Nutrition system unit tests
├── test_workout_system.py          # Workout system unit tests
├── test_integration_workflows.py   # Integration workflow tests
└── test_performance_accessibility.py # Performance and accessibility tests
```

## Test Categories

### 1. Unit Tests (test_*_system.py)

**Profile System Tests:**
- User profile creation and validation
- Profile data persistence and retrieval
- Profile wizard functionality
- Data validation and error handling

**Nutrition System Tests:**
- Nutrition calculation algorithms
- OCR text extraction and processing
- API integration and fallback handling
- Meal optimization logic

**Workout System Tests:**
- Exercise API integration
- Workout generation algorithms
- Exercise filtering and selection
- Progression logic implementation

### 2. Integration Tests (test_integration_workflows.py)

**Complete User Workflows:**
- Onboarding flow from start to dashboard
- OCR to nutrition optimization pipeline
- Workout generation to form checking workflow
- End-to-end user journey testing

### 3. Performance Tests (test_performance_accessibility.py)

**MediaPipe Performance:**
- Pose detection initialization time
- Frame processing speed
- Memory usage monitoring
- CPU usage optimization
- Multi-resolution performance

**PWA Functionality:**
- Service worker performance
- Offline functionality
- Push notification system
- Installation flow testing

**Accessibility Compliance:**
- WCAG 2.1 compliance testing
- Color contrast validation
- Keyboard navigation
- Screen reader compatibility
- Responsive design accessibility

## Running Tests

### Prerequisites

```bash
pip install pytest pytest-cov pytest-mock pytest-timeout
```

### Run All Tests

```bash
# Run complete test suite
python tests/test_runner.py

# Or using pytest directly
pytest tests/ -v
```

### Run Specific Test Categories

```bash
# Unit tests only
python tests/test_runner.py unit

# Integration tests only
python tests/test_runner.py integration

# Performance tests only
python tests/test_runner.py performance

# Generate coverage report
python tests/test_runner.py coverage
```

### Run Individual Test Files

```bash
# Profile system tests
pytest tests/test_profile_system.py -v

# Nutrition system tests
pytest tests/test_nutrition_system.py -v

# Workout system tests
pytest tests/test_workout_system.py -v

# Integration workflow tests
pytest tests/test_integration_workflows.py -v

# Performance and accessibility tests
pytest tests/test_performance_accessibility.py -v
```

### Run Tests with Coverage

```bash
pytest tests/ --cov=src --cov-report=html --cov-report=term-missing
```

## Test Fixtures

### Available Fixtures (conftest.py)

- `mock_streamlit`: Mock Streamlit session state and secrets
- `temp_storage_dir`: Temporary directory for storage testing
- `sample_user_profile`: Sample user profile data
- `sample_nutrition_data`: Sample nutrition database
- `sample_exercise_data`: Sample exercise database
- `mock_api_response`: Mock API response generator

### Usage Example

```python
def test_profile_creation(sample_user_profile):
    """Test using sample profile fixture"""
    assert sample_user_profile.name == "Test User"
    assert sample_user_profile.age == 20
```

## Test Markers

Use pytest markers to categorize and run specific test types:

```bash
# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration

# Run only performance tests
pytest -m performance

# Run only accessibility tests
pytest -m accessibility

# Skip slow tests
pytest -m "not slow"
```

## Mocking Strategy

### Streamlit Mocking
- Mock `st.session_state` for state management tests
- Mock `st.secrets` for configuration tests
- Mock Streamlit components for UI tests

### API Mocking
- Mock external API calls (ExerciseDB, Nutrition APIs)
- Mock MediaPipe pose detection
- Mock OCR text extraction
- Test both success and failure scenarios

### File System Mocking
- Mock file operations for storage tests
- Use temporary directories for file tests
- Mock image processing operations

## Performance Testing

### MediaPipe Performance Benchmarks
- Initialization time: < 5 seconds
- Frame processing: < 100ms per frame
- Memory usage: < 100MB increase for 50 frames
- CPU usage: < 80% average during processing

### PWA Performance Benchmarks
- Service worker registration: < 2 seconds
- Cache operations: < 500ms
- Offline fallback: < 1 second
- Push notification setup: < 3 seconds

## Accessibility Testing

### WCAG 2.1 Compliance Checks
- Color contrast ratios (4.5:1 minimum)
- Keyboard navigation support
- ARIA labels and roles
- Focus management
- Text scaling support (up to 200%)
- Alternative text for images
- Form accessibility
- Multimedia accessibility

### Browser Compatibility
- Feature detection for PWA features
- Polyfill loading for older browsers
- CSS fallbacks for unsupported features
- Cross-browser testing requirements

## Continuous Integration

### GitHub Actions Integration

```yaml
name: Test Suite
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.9
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: python tests/test_runner.py
      - name: Upload coverage
        uses: codecov/codecov-action@v1
```

## Test Data Management

### Sample Data
- User profiles with various configurations
- Nutrition data for common Indian foods
- Exercise database with different categories
- Workout templates for testing

### Test Database
- In-memory storage for fast tests
- Isolated test data for each test
- Cleanup after each test run

## Debugging Tests

### Common Issues
- Import path problems: Ensure `src/` is in Python path
- Mock setup: Verify mocks are properly configured
- Async operations: Use proper async test patterns
- Resource cleanup: Ensure proper teardown

### Debug Commands

```bash
# Run with detailed output
pytest tests/ -v -s

# Run specific test with debugging
pytest tests/test_profile_system.py::TestUserProfile::test_profile_creation -v -s

# Run with pdb debugger
pytest tests/ --pdb

# Run with coverage and debug info
pytest tests/ --cov=src --cov-report=term-missing -v
```

## Test Maintenance

### Regular Tasks
- Update test data when features change
- Add tests for new functionality
- Review and update performance benchmarks
- Maintain accessibility compliance
- Update mocks for API changes

### Best Practices
- Write descriptive test names
- Use appropriate fixtures
- Mock external dependencies
- Test both success and failure cases
- Maintain good test coverage (>80%)
- Keep tests fast and isolated
- Document complex test scenarios

## Reporting

### Coverage Reports
- HTML coverage report: `tests/coverage_html/index.html`
- Terminal coverage summary
- Coverage badges for README

### Performance Reports
- MediaPipe performance metrics
- PWA functionality benchmarks
- Accessibility compliance scores
- Cross-browser compatibility results

### Test Results
- JUnit XML format for CI integration
- HTML test reports
- Performance trend analysis
- Accessibility audit results