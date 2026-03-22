# Backend Test Suite

Comprehensive pytest test suite for the Tourism Guide Chatbot FastAPI backend.

## Overview

This test suite provides extensive coverage for the FastAPI backend including:

- **Chat Endpoint** (`test_chat.py`) - 50+ tests
  - Message handling with tourism questions
  - Intent detection
  - Session management
  - Error handling

- **Destinations Endpoint** (`test_destinations.py`) - 40+ tests
  - Get all destinations
  - Search functionality (by name, state, etc.)
  - Search filters
  - Error handling

- **Weather Endpoint** (`test_weather.py`) - 50+ tests
  - Weather for various cities
  - Response format validation
  - Temperature formatting
  - Forecast data
  - Error handling

- **Itinerary Endpoint** (`test_itinerary.py`) - 50+ tests
  - Generating itineraries with various parameters
  - Different travel styles
  - Various durations
  - Group types
  - Error handling

- **Models & Schemas** (`test_models.py`) - 40+ tests
  - Pydantic model validation
  - Data serialization
  - Field constraints
  - Edge cases
  - Health endpoints
  - CORS configuration

- **Configuration** (`conftest.py`)
  - FastAPI TestClient fixture
  - Mock services and APIs
  - Sample test data
  - Reusable fixtures

## Total Test Count: 230+ test cases

## Installation

### Prerequisites
- Python 3.8+
- FastAPI backend installed and configured
- Environment variables set up

### Install Dependencies

All required dependencies are already in `requirements.txt`:

```bash
cd backend
pip install -r requirements.txt
```

Key testing libraries:
- `pytest==7.4.4` - Test framework
- `pytest-asyncio==0.23.2` - Async test support
- `httpx==0.26.0` - Async HTTP client
- `unittest.mock` - Built-in mocking library

## Running Tests

### Run All Tests
```bash
cd backend
pytest
```

### Run Tests with Verbose Output
```bash
pytest -v
```

### Run Tests with Coverage Report
```bash
pytest --cov=app --cov-report=html
```

### Run Specific Test File
```bash
pytest tests/test_chat.py -v
```

### Run Specific Test Class
```bash
pytest tests/test_chat.py::TestChatEndpoint -v
```

### Run Specific Test Case
```bash
pytest tests/test_chat.py::TestChatEndpoint::test_chat_message_jaipur_question -v
```

### Run Tests with Different Markers
```bash
# Run only fast tests (if markers are set up)
pytest -m "not slow"
```

### Run Tests with Custom Output
```bash
# JUnit XML output (good for CI/CD)
pytest --junit-xml=test_results.xml

# HTML report
pytest --html=report.html
```

## Test Structure

### conftest.py
Provides all necessary pytest fixtures:

- **Fixtures for API Testing**
  - `client` - FastAPI TestClient
  - `full_test_setup` - All services patched

- **Sample Data Fixtures**
  - `sample_destinations` - 3 destinations
  - `sample_weather` - Weather data
  - `sample_itinerary` - 3-day itinerary
  - `sample_groq_response` - Groq API response

- **Mock Service Fixtures**
  - `mock_supabase_service` - Database mock
  - `mock_groq_client` - LLM API mock
  - `mock_chatbot` - Chatbot service mock
  - `mock_intent_detector` - Intent detection mock
  - `mock_itinerary_generator` - Itinerary generation mock
  - `mock_session_manager` - Session management mock

- **Patch Fixtures**
  - `patch_all_services` - Patches all services at once
  - `patch_openweather_request` - Weather API mock

### Test Files

#### test_chat.py
Tests for `/api/v1/chat/message` endpoint:

**Classes:**
- `TestChatEndpoint` - Core message handling
- `TestIntentDetection` - Intent detection
- `TestSessionManagement` - Session persistence
- `TestErrorHandling` - Error scenarios

**Sample Tests:**
```python
def test_chat_message_jaipur_question(client, patch_all_services)
def test_chat_message_creates_new_session(client, patch_all_services)
def test_chat_message_intent_detection(client, patch_all_services)
def test_chat_message_empty_text(client, patch_all_services)
```

#### test_destinations.py
Tests for `/api/v1/destinations` endpoints:

**Classes:**
- `TestGetDestinations` - Get all destinations
- `TestSearchDestinations` - Search functionality
- `TestDestinationFilters` - Filter options
- `TestDestinationDetails` - Detail fields
- `TestErrorHandling` - Error scenarios

**Sample Tests:**
```python
def test_get_all_destinations(client, patch_all_services)
def test_search_jaipur_by_name(client, patch_all_services)
def test_search_by_state(client, patch_all_services)
def test_search_nonexistent_destination(client, patch_all_services)
```

#### test_weather.py
Tests for `/api/v1/weather` endpoint:

**Classes:**
- `TestWeatherEndpoint` - Core weather data
- `TestWeatherForecast` - Forecast data
- `TestWeatherErrorHandling` - Error scenarios
- `TestWeatherMultipleCities` - Multi-city testing
- `TestWeatherDataFormatting` - Data format validation

**Sample Tests:**
```python
def test_get_weather_jaipur(client, patch_openweather_request)
def test_weather_has_temperature(client, patch_openweather_request)
def test_weather_temperature_is_numeric(client, patch_openweather_request)
def test_weather_has_forecast(client, patch_openweather_request)
```

#### test_itinerary.py
Tests for `/api/v1/itinerary` endpoints:

**Classes:**
- `TestGenerateItinerary` - Generation functionality
- `TestItineraryTravelStyles` - Different travel styles
- `TestItineraryDurations` - Different durations
- `TestItineraryGroupTypes` - Different group types
- `TestItineraryEndpoint` - GET endpoints
- `TestItineraryErrorHandling` - Error scenarios

**Sample Tests:**
```python
def test_generate_itinerary_jaipur_3_days(client, patch_itinerary_generator)
def test_budget_travel_style(client, patch_itinerary_generator)
def test_week_long_itinerary(client, patch_itinerary_generator)
def test_family_itinerary(client, patch_itinerary_generator)
```

#### test_models.py
Tests for Pydantic models and general app functionality:

**Classes:**
- `TestMessageModels` - Chat models
- `TestDestinationModels` - Destination models
- `TestWeatherModels` - Weather models
- `TestItineraryModels` - Itinerary models
- `TestHealthEndpoints` - Health checks
- `TestCORSConfiguration` - CORS settings
- `TestDataSerialization` - Model serialization
- `TestDataValidation` - Field validation
- `TestEdgeCases` - Edge case handling

**Sample Tests:**
```python
def test_message_request_valid()
def test_destination_valid()
def test_weather_condition_valid()
def test_itinerary_request_valid()
def test_root_endpoint(client)
```

## Mocking Strategy

### Services Mocked

1. **Supabase Service**
   - `get_all_destinations()` - Returns sample destinations
   - `search_destinations()` - Filters destinations
   - `get_hotels()` - Returns sample hotels
   - `get_restaurants()` - Returns sample restaurants
   - `get_attractions()` - Returns sample attractions

2. **Groq LLM Client**
   - Chat completion API
   - Returns contextual responses
   - Handles different question types

3. **Chatbot Service**
   - `get_response()` - Returns AI responses
   - Mocks full chatbot logic

4. **Intent Detector**
   - `detect_intent()` - Returns intent detection
   - Handles different intent types

5. **Itinerary Generator**
   - `generate_itinerary()` - Returns structured itineraries
   - Handles different travel styles

6. **Session Manager**
   - Session creation and retrieval
   - Message history management

7. **OpenWeatherMap API**
   - Weather data endpoint
   - Forecast data

## Example Usage

### Running Tests in CI/CD

```bash
# GitHub Actions example
- name: Run PyTest
  run: |
    cd backend
    pytest --cov=app --cov-report=xml --junit-xml=test_results.xml

- name: Upload Coverage
  uses: codecov/codecov-action@v3
  with:
    file: ./backend/coverage.xml
```

### Running Tests Locally with Auto-Reload

```bash
# Install pytest-watch for auto-reload
pip install pytest-watch

# Run tests with auto-reload
cd backend
ptw
```

### Debugging a Single Test

```bash
# Run with print statements visible
pytest tests/test_chat.py::TestChatEndpoint::test_chat_message_jaipur_question -v -s

# Run with pdb debugger
pytest tests/test_chat.py -v --pdb
```

## Expected Output

```
$ pytest -v

test_chat.py::TestChatEndpoint::test_chat_message_jaipur_question PASSED      [  0%]
test_chat.py::TestChatEndpoint::test_chat_message_goa_question PASSED         [  1%]
test_chat.py::TestChatEndpoint::test_chat_message_weather_question PASSED     [  2%]
...
test_models.py::TestEdgeCases::test_numeric_values_boundaries PASSED          [100%]

================================ 230 passed in 12.34s ================================
```

## Test Coverage

### Target Coverage
- **Model Layer**: 95%+ coverage
- **Schema Layer**: 100% coverage
- **Route Layer**: 80%+ coverage
- **Overall**: 85%+ coverage

### Generate Coverage Report

```bash
pytest --cov=app --cov-report=html

# Open coverage report
# On Windows:
start htmlcov/index.html

# On macOS:
open htmlcov/index.html

# On Linux:
xdg-open htmlcov/index.html
```

## Troubleshooting

### Import Errors

If you get import errors, make sure:
1. Backend is set up correctly
2. All dependencies are installed: `pip install -r requirements.txt`
3. Python path includes the backend directory
4. Environment variables are set

### Mock Not Working

If mocks aren't working:
1. Check that patch paths are correct
2. Verify services are imported from correct locations
3. Ensure mock methods match actual method signatures
4. Check fixture dependencies are properly passed

### Async Test Issues

For async test issues:
1. Ensure `pytest-asyncio` is installed
2. Use `@pytest.mark.asyncio` for async tests
3. Use `AsyncMock` for async functions
4. Run with: `pytest --asyncio-mode=auto`

### Connection Errors

If tests try to make real API calls:
1. Verify all patches are applied
2. Check that fixtures are passed to test functions
3. Review conftest.py for missing patches
4. Ensure mocks are returning valid data

## Adding New Tests

### Template for New Test

```python
# tests/test_newfeature.py

import pytest
from unittest.mock import patch

class TestNewFeature:
    """Test suite for new feature."""
    
    def test_new_feature_basic(self, client, patch_all_services):
        """Test basic new feature functionality."""
        response = client.get("/api/v1/new-endpoint")
        
        assert response.status_code == 200
        data = response.json()
        assert "expected_field" in data
    
    def test_new_feature_error_handling(self, client, patch_all_services):
        """Test error handling."""
        response = client.post(
            "/api/v1/new-endpoint",
            json={"invalid": "data"}
        )
        
        assert response.status_code in [400, 422]
```

### Adding New Fixtures

```python
# In conftest.py

@pytest.fixture
def mock_new_service():
    """Mock new service."""
    mock_service = AsyncMock()
    
    async def mock_method():
        return {"result": "success"}
    
    mock_service.method = mock_method
    return mock_service

@pytest.fixture
def patch_new_service(mock_new_service):
    """Patch new service."""
    with patch("app.services.new.get_service", return_value=mock_new_service):
        yield mock_new_service
```

## Continuous Integration

### GitHub Actions Example

```yaml
name: Backend Tests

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
      run: |
        cd backend
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        cd backend
        pytest --cov=app --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v2
```

## Performance Benchmarking

To measure test performance:

```bash
# Show slowest 10 tests
pytest --durations=10

# Show all test durations
pytest -v --durations=0
```

## Best Practices

1. **Use Fixtures**: Leverage pytest fixtures for setup/teardown
2. **Mock External Services**: Always mock external API calls
3. **Test Edge Cases**: Include boundary conditions and error scenarios
4. **Isolate Tests**: Each test should be independent
5. **Use Meaningful Names**: Test names should describe what they test
6. **Keep Tests Small**: Each test should verify one thing
7. **Avoid Hard Coding**: Use fixtures and parametrize when possible
8. **Test Documentation**: Add docstrings to test classes/methods

## Additional Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [FastAPI Testing](https://fastapi.tiangolo.com/advanced/testing-dependencies/)
- [Unittest.mock Documentation](https://docs.python.org/3/library/unittest.mock.html)
- [Pydantic Validation](https://docs.pydantic.dev/)

## Support

For issues with the test suite:
1. Check this README
2. Review test file comments
3. Examine conftest.py fixtures
4. Check error messages carefully
5. Run with `-v` and `-s` flags for verbose output

---

**Last Updated**: January 2024
**Backend Version**: 1.0.0
**Test Suite Version**: 1.0.0
