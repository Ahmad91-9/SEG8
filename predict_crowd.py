"""
Crowd prediction helper module
Loads ML model and encoders with caching for efficient predictions
"""
import os
import sys
import pickle
import numpy as np
import pandas as pd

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
    """Load a pickle file with compatibility handling for Python 3.13+
    
    Python 3.13 has stricter pickle requirements. This function tries multiple
    loading strategies to ensure compatibility.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Model file not found: {file_path}")
    
    # Strategy 1: Use joblib (recommended for sklearn models, handles compatibility better)
    if JOBLIB_AVAILABLE:
        try:
            return joblib.load(file_path)
        except Exception as joblib_error:
            # If joblib fails with STACK_GLOBAL error, try pickle workarounds
            error_msg = str(joblib_error)
            if "STACK_GLOBAL" not in error_msg:
                # If it's a different error, re-raise it
                raise Exception(f"Joblib failed to load {file_name}: {joblib_error}")
            # Otherwise, continue to pickle fallback
    
    # Strategy 2: Try standard pickle (for Python 3.13+ compatibility)
    try:
        with open(file_path, 'rb') as f:
            return pickle.load(f)
    except (ValueError, TypeError, AttributeError) as pickle_error:
        error_msg = str(pickle_error)
        if "STACK_GLOBAL" in error_msg:
            # Python 3.13 compatibility issue - try workaround
            # This error occurs when pickle files have incompatible bytecode
            raise Exception(
                f"Pickle compatibility error loading {file_name}: {error_msg}. "
                f"This file may need to be re-saved with a compatible pickle protocol. "
                f"Try re-saving the model with: joblib.dump(model, '{file_name}')"
            )
        else:
            raise Exception(f"Error loading {file_name} with pickle: {pickle_error}")

def _load_models():
    """Load ML model and encoders (cached, only loads once)"""
    global _model, _encoder_weather, _encoder_event, _models_loaded
    
    if _models_loaded:
        print("Models already loaded, using cache", flush=True)
        return
    
    print("=" * 60, flush=True)
    print("Loading ML models for crowd prediction...", flush=True)
    print("=" * 60, flush=True)
    
    try:
        # Get the directory where this file is located
        current_dir = os.path.dirname(os.path.abspath(__file__))
        print(f"Current directory: {current_dir}", flush=True)
        
        # Model files are in blueprints/Models/ directory
        models_dir = os.path.join(current_dir, 'blueprints', 'Models')
        print(f"Models directory: {models_dir}", flush=True)
        
        # Load model and encoders
        model_path = os.path.join(models_dir, 'crowd_model.pkl')
        weather_encoder_path = os.path.join(models_dir, 'encoder_weather.pkl')
        event_encoder_path = os.path.join(models_dir, 'encoder_event.pkl')
        
        # Check if files exist
        print(f"Checking for model files...", flush=True)
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found: {model_path}")
        print(f"  ✓ Found: {model_path}", flush=True)
        
        if not os.path.exists(weather_encoder_path):
            raise FileNotFoundError(f"Encoder file not found: {weather_encoder_path}")
        print(f"  ✓ Found: {weather_encoder_path}", flush=True)
        
        if not os.path.exists(event_encoder_path):
            raise FileNotFoundError(f"Encoder file not found: {event_encoder_path}")
        print(f"  ✓ Found: {event_encoder_path}", flush=True)
        
        # Load with compatibility handling
        print(f"\nLoading ML model from: {model_path}", flush=True)
        _model = _load_pickle_file(model_path, 'crowd_model.pkl')
        print("  ✓ Model loaded successfully", flush=True)
        
        print(f"\nLoading weather encoder from: {weather_encoder_path}", flush=True)
        _encoder_weather = _load_pickle_file(weather_encoder_path, 'encoder_weather.pkl')
        print("  ✓ Weather encoder loaded successfully", flush=True)
        
        print(f"\nLoading event encoder from: {event_encoder_path}", flush=True)
        _encoder_event = _load_pickle_file(event_encoder_path, 'encoder_event.pkl')
        print("  ✓ Event encoder loaded successfully", flush=True)
        
        _models_loaded = True
        print("\n" + "=" * 60, flush=True)
        print("✓ ML models loaded successfully and ready for predictions!", flush=True)
        print("=" * 60 + "\n", flush=True)
    except Exception as e:
        print("\n" + "=" * 60, flush=True)
        print(f"ERROR loading ML models: {e}", flush=True)
        print("=" * 60, flush=True)
        import traceback
        traceback.print_exc()
        raise

def predict_crowd(holiday, weather, location_capacity, registrations, ticket_price, day_of_week, month, event_type):
    """
    Predict crowd attendance using the trained ML model
    
    Args:
        holiday: 0 or 1
        weather: string (sunny, rainy, cloudy, stormy, foggy, windy)
        location_capacity: integer
        registrations: integer
        ticket_price: integer/float
        day_of_week: integer (1-7)
        month: integer (1-12)
        event_type: string (e.g., tech_meetup, seminar, convocation, sports_gala, etc.)
    
    Returns:
        int: Predicted attendance
    """
    # Load models if not already loaded
    print("predict_crowd() called - loading models if needed...", flush=True)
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
    
    # Encode categorical fields
    try:
        encoded_weather = _encoder_weather.transform([weather])[0]
    except ValueError:
        # Get available weather options if possible
        try:
            available_weather = list(_encoder_weather.classes_)
        except:
            available_weather = ['sunny', 'rainy', 'cloudy', 'stormy', 'foggy', 'windy']
        raise ValueError(f"Invalid weather value: {weather}. Must be one of: {', '.join(available_weather)}")
    
    try:
        encoded_event_type = _encoder_event.transform([event_type])[0]
    except ValueError:
        # Get available event types if possible
        try:
            available_events = list(_encoder_event.classes_)
        except:
            available_events = ['tech_meetup', 'seminar', 'convocation', 'sports_gala', 'workshop', 'cultural_show', 'music_fest', 'orientation', 'job_fair', 'guest_lecture', 'competition']
        raise ValueError(f"Invalid event_type value: {event_type}. Must be one of: {', '.join(available_events)}")
    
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

def preload_models():
    """
    Preload models on application startup.
    This ensures models are loaded and validated before the first request.
    """
    try:
        print("\n" + "=" * 60)
        print("Preloading ML models on startup...")
        print("=" * 60)
        _load_models()
        print("✓ Models preloaded successfully!\n")
    except Exception as e:
        print(f"\n⚠ WARNING: Failed to preload ML models: {e}")
        print("Models will be loaded on first prediction request.\n")
        # Don't raise - allow app to start even if models fail to load

