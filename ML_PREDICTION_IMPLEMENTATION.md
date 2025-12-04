# ML-Based Crowd Prediction Implementation Summary

## Overview
This document summarizes the implementation of automatic ML-based crowd prediction per event, showing predicted attendance, risk levels, and comparison graphs in the event management table.

## Changes Made

### 1. Backend Changes

#### A. Created `ml/predictor.py`
- **Location**: `ml/predictor.py`
- **Purpose**: Helper module to load ML models and encoders (lazy loading) and make predictions
- **Key Features**:
  - Global caching of models and encoders (loaded once)
  - Handles missing/unseen categories gracefully
  - Validates all input parameters
  - Returns integer predictions

#### B. Added API Routes in `blueprints/api.py`

**Route 1: `GET /api/event/<event_id>/prediction`**
- Loads event from database
- Extracts features (holiday, weather, capacity, registrations, ticket_price, day_of_week, month, event_type)
- Makes ML prediction using `ml/predictor.py`
- Calculates risk level based on ratio (predicted / capacity):
  - `r < 0.4` → "low" (green badge)
  - `0.4 ≤ r < 0.7` → "medium" (yellow badge)
  - `0.7 ≤ r ≤ 1.0` → "high" (red badge)
  - `r > 1.0` → "overbooked" (black badge)
- Returns JSON with prediction, capacity, registrations, risk, and ratio

**Route 2: `GET /api/event/<event_id>/graph`**
- Loads event and generates prediction
- Creates bar chart using matplotlib (Agg backend for PNG)
- Compares: Capacity, Registrations, Predicted Attendance
- Returns PNG image via Flask `send_file`

#### C. Helper Functions
- `_parse_event_date()`: Robust date parsing from various formats (ISO, string, datetime objects)

### 2. Frontend Changes

#### A. Updated Event Table Template
**File**: `templates/pages/admin/events_form/index.html`

**New Columns Added**:
1. **Prediction Column**: Shows predicted attendance value and ratio percentage
2. **Risk Level Column**: Shows colored badge (green/yellow/red/black)
3. **Graph Column**: "View Graph" button to open modal

**Features**:
- Dynamic loading of predictions via JavaScript fetch API
- Loading indicators while fetching data
- Error handling for failed predictions
- Responsive design maintained

#### B. JavaScript Enhancements

**Functions Added**:
1. `fetchEventPrediction(eventId)`: Fetches prediction data for an event
2. `updateEventPrediction(eventId, data)`: Updates table cells with prediction data
3. `updateEventPredictionError(eventId, errorMsg)`: Handles error states
4. `showGraphModal(eventId)`: Opens modal with graph image

**Auto-Loading**:
- Predictions are automatically fetched for all events on page load
- Uses async fetch for non-blocking performance

#### C. Styling

**Risk Badge Colors**:
- `.risk-badge.low`: Green (#10b981)
- `.risk-badge.medium`: Yellow (#f59e0b)
- `.risk-badge.high`: Red (#ef4444)
- `.risk-badge.overbooked`: Black (#1f2937)

### 3. Dependencies

**Added to `requirements.txt`**:
- `matplotlib>=3.5.0` - For graph generation
- `numpy>=1.21.0` - For numerical operations
- `pandas>=1.3.0` - For data manipulation
- `scikit-learn>=1.0.0` - For ML model support
- `joblib>=1.0.0` - For model loading

## File Structure

```
project_root/
├── ml/
│   ├── __init__.py          # NEW - ML module init
│   └── predictor.py          # NEW - Prediction helper
├── blueprints/
│   └── api.py                # MODIFIED - Added 2 new routes
├── templates/
│   └── pages/
│       └── admin/
│           └── events_form/
│               └── index.html  # MODIFIED - Added columns & JS
└── requirements.txt            # MODIFIED - Added dependencies
```

## API Endpoints

### GET `/api/event/<event_id>/prediction`
**Returns**:
```json
{
  "success": true,
  "prediction": 123,
  "capacity": 200,
  "registrations": 50,
  "risk": "high",
  "ratio": 0.85
}
```

### GET `/api/event/<event_id>/graph`
**Returns**: PNG image (Content-Type: image/png)

## Feature Extraction

The prediction uses the following features from events:

1. **holiday** (0/1): Determined by weekend check (Saturday=6, Sunday=7)
2. **weather** (string): From event.weather field (default: "sunny")
3. **location_capacity** (int): From event.capacity (default: 100 if 0)
4. **registrations** (int): From event.registered (default: 0)
5. **ticket_price** (float): From event.price (default: 0)
6. **day_of_week** (1-7): Calculated from start_date (1=Monday, 7=Sunday)
7. **month** (1-12): Extracted from start_date
8. **event_type** (string): From event.event_type (default: "general")

## Error Handling

- **Missing Event**: Returns 404 with error message
- **Prediction Failure**: Shows error in prediction column
- **Missing Features**: Uses sensible defaults
- **Capacity = 0**: Falls back to 100 to prevent division by zero
- **Invalid Dates**: Falls back to current date

## Testing

### Manual Testing Steps

1. **Start the Flask application**:
   ```bash
   python app.py
   ```

2. **Navigate to Event Management page**:
   - Login as admin
   - Go to `/admin/events/manage`

3. **Verify Predictions Load**:
   - Table should show "Loading..." initially
   - Predictions should populate automatically
   - Each row should show:
     - Prediction value with percentage
     - Risk badge with color
     - "View Graph" button

4. **Test Graph Modal**:
   - Click "View Graph" button
   - Modal should open with bar chart
   - Click outside or press Escape to close

5. **Test API Endpoints** (using curl):

   ```bash
   # Test prediction endpoint
   curl http://localhost:5000/api/event/<event_id>/prediction
   
   # Test graph endpoint (save to file)
   curl http://localhost:5000/api/event/<event_id>/graph -o graph.png
   ```

### Example curl Commands

Replace `<event_id>` with an actual event ID from your database:

```bash
# Get prediction
curl -X GET http://localhost:5000/api/event/YOUR_EVENT_ID/prediction

# Get graph (save as PNG)
curl -X GET http://localhost:5000/api/event/YOUR_EVENT_ID/graph -o test_graph.png
```

## Issues & TODOs

### Current Limitations
1. Holiday detection is simplified (only checks weekends)
   - Can be enhanced with a holiday calendar API
2. Weather defaults to "sunny" if not set
   - Could integrate with weather API for predictions
3. Graph modal doesn't refresh automatically
   - Can add refresh button if needed

### Future Enhancements
- [ ] Add caching for predictions (Redis/Memcached)
- [ ] Add prediction history tracking
- [ ] Enhance holiday detection with actual calendar
- [ ] Add weather API integration
- [ ] Add batch prediction endpoint
- [ ] Add prediction confidence scores

## Notes

- Models are loaded lazily (first prediction triggers load)
- Models are cached globally after first load (performance optimization)
- All predictions are made server-side for security
- Graph generation uses Agg backend (no GUI required)
- Modal auto-dismisses on click outside or Escape key

## Security Considerations

- All API routes use `@safe_route()` decorator for error handling
- GET methods only (no data modification)
- Event existence checked before processing
- Input validation on all features
- No public file access - images generated on-demand

