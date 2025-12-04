"""
ML Predictor - Load models and make predictions for crowd attendance
"""
import os
import sys
import pickle
import numpy as np
import pandas as pd
from datetime import datetime

# Try importing joblib for better sklearn model compatibility
try:
    import joblib
    JOBLIB_AVAILABLE = True
except ImportError:
    JOBLIB_AVAILABLE = False

# Global cache for models and encoders
_model = None
_encoder_weather = None
_encoder_event = None
_models_loaded = False

def _load_pickle_file(file_path, file_name):
    """Load a pickle file with compatibility handling"""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Model file not found: {file_path}")
    
    # Strategy 1: Use joblib (recommended for sklearn models)
    if JOBLIB_AVAILABLE:
        try:
            return joblib.load(file_path)
        except Exception as joblib_error:
            error_msg = str(joblib_error)
            if "STACK_GLOBAL" not in error_msg:
                raise Exception(f"Joblib failed to load {file_name}: {joblib_error}")
    
    # Strategy 2: Try standard pickle
    try:
        with open(file_path, 'rb') as f:
            return pickle.load(f)
    except Exception as pickle_error:
        raise Exception(f"Error loading {file_name} with pickle: {pickle_error}")

def _load_models():
    """Load ML model and encoders (cached, only loads once - lazy load)"""
    global _model, _encoder_weather, _encoder_event, _models_loaded
    
    if _models_loaded:
        return
    
    try:
        # Get the directory where this file is located (ml/)
        current_dir = os.path.dirname(os.path.abspath(__file__))
        # Go up one level to get project root (EMS_Website_UOS/)
        project_root = os.path.dirname(current_dir)
        
        # Model files are in blueprints/Models/ directory (relative to project root)
        models_dir = os.path.join(project_root, 'blueprints', 'Models')
        
        # Debug: Print paths for troubleshooting
        print(f"ML Predictor: Current file dir: {current_dir}", flush=True)
        print(f"ML Predictor: Project root: {project_root}", flush=True)
        print(f"ML Predictor: Models dir: {models_dir}", flush=True)
        
        # Load model and encoders
        model_path = os.path.join(models_dir, 'crowd_model.pkl')
        weather_encoder_path = os.path.join(models_dir, 'encoder_weather.pkl')
        event_encoder_path = os.path.join(models_dir, 'encoder_event.pkl')
        
        # Check if files exist
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found: {model_path}")
        if not os.path.exists(weather_encoder_path):
            raise FileNotFoundError(f"Encoder file not found: {weather_encoder_path}")
        if not os.path.exists(event_encoder_path):
            raise FileNotFoundError(f"Encoder file not found: {event_encoder_path}")
        
        # Load with compatibility handling
        _model = _load_pickle_file(model_path, 'crowd_model.pkl')
        _encoder_weather = _load_pickle_file(weather_encoder_path, 'encoder_weather.pkl')
        _encoder_event = _load_pickle_file(event_encoder_path, 'encoder_event.pkl')
        
        _models_loaded = True
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise

def predict_attendance(holiday, weather, location_capacity, registrations, 
                      ticket_price, day_of_week, month, event_type):
    """
    Predict crowd attendance using the trained ML model
    
    Args:
        holiday: 0 or 1
        weather: string (sunny, rainy, cloudy, stormy, foggy, windy)
        location_capacity: integer
        registrations: integer
        ticket_price: integer/float
        day_of_week: integer (1-7, where 1=Monday, 7=Sunday)
        month: integer (1-12)
        event_type: string (e.g., tech_meetup, seminar, convocation, sports_gala, etc.)
    
    Returns:
        int: Predicted attendance
    """
    # Load models if not already loaded (lazy load)
    _load_models()
    
    if _model is None or _encoder_weather is None or _encoder_event is None:
        raise Exception("ML models not available. Please ensure model files are in blueprints/Models/")
    
    # Validate inputs
    if holiday not in [0, 1]:
        raise ValueError("Holiday must be 0 or 1")
    if day_of_week < 1 or day_of_week > 7:
        raise ValueError("Day of week must be between 1 and 7")
    if month < 1 or month > 12:
        raise ValueError("Month must be between 1 and 12")
    if location_capacity < 0:
        raise ValueError("Location capacity must be non-negative")
    if registrations < 0:
        raise ValueError("Registrations must be non-negative")
    if ticket_price < 0:
        raise ValueError("Ticket price must be non-negative")
    
    # Normalize weather and event_type to lowercase
    weather = str(weather).strip().lower()
    event_type = str(event_type).strip().lower()
    
    # Encode categorical fields with error handling
    try:
        encoded_weather = _encoder_weather.transform([weather])[0]
    except (ValueError, AttributeError):
        # Fallback for unseen categories
        try:
            available_weather = list(_encoder_weather.classes_)
            # Use first available as fallback
            encoded_weather = _encoder_weather.transform([available_weather[0]])[0]
        except:
            # Ultimate fallback
            encoded_weather = 0
    
    try:
        encoded_event_type = _encoder_event.transform([event_type])[0]
    except (ValueError, AttributeError):
        # Fallback for unseen categories
        try:
            available_events = list(_encoder_event.classes_)
            # Use first available as fallback
            encoded_event_type = _encoder_event.transform([available_events[0]])[0]
        except:
            # Ultimate fallback
            encoded_event_type = 0
    
    # Construct feature array in exact order used for training
    # Order: holiday, weather, location_capacity, registrations, ticket_price, day_of_week, month, event_type
    features = np.array([[
        int(holiday),
        int(encoded_weather),
        int(location_capacity),
        int(registrations),
        float(ticket_price),
        int(day_of_week),
        int(month),
        int(encoded_event_type)
    ]])
    
    # Make prediction
    predicted_attendance = int(_model.predict(features)[0])
    
    # Ensure prediction is non-negative
    predicted_attendance = max(0, predicted_attendance)
    
    return predicted_attendance

