"""
Async data loading utilities
"""
from typing import Callable, Any
import json

def create_async_response(data: Any, success: bool = True, message: str = '') -> dict:
    """
    Create standardized async response
    
    Args:
        data: Response data
        success: Whether the operation was successful
        message: Optional message
    
    Returns:
        Dictionary with standardized response format
    """
    return {
        'success': success,
        'data': data,
        'message': message
    }

def json_response(data: Any, status_code: int = 200) -> tuple:
    """
    Create JSON response with proper headers
    
    Args:
        data: Response data
        status_code: HTTP status code
    
    Returns:
        Tuple of (response, status_code)
    """
    from flask import jsonify
    return jsonify(data), status_code

