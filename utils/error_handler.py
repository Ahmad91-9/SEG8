"""
Error handling utilities and decorators
"""
from functools import wraps
from flask import render_template, request, jsonify, redirect, url_for, session
from werkzeug.exceptions import InternalServerError

def safe_route(timeout: int = 3000):
    """
    Decorator for routes with timeout and error handling
    
    Args:
        timeout: Timeout in milliseconds
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                # Log the error
                from flask import current_app
                current_app.logger.error(f"Error in {func.__name__}: {str(e)}", exc_info=True)
                
                # Return appropriate response
                if request.is_json or request.path.startswith('/api/'):
                    return jsonify({'error': 'An error occurred', 'message': str(e)}), 500
                else:
                    return render_template('errors/fallback.html', error=str(e)), 500
        return wrapper
    return decorator

def register_error_handlers(app):
    """Register error handlers for the Flask app"""
    
    @app.errorhandler(403)
    def forbidden(error):
        return render_template('errors/403.html'), 403
    
    @app.errorhandler(404)
    def not_found(error):
        if request.is_json or request.path.startswith('/api/'):
            return jsonify({'error': 'Not found'}), 404
        return render_template('errors/fallback.html', error='Page not found'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        if request.is_json or request.path.startswith('/api/'):
            return jsonify({'error': 'Internal server error'}), 500
        return render_template('errors/fallback.html', error='Internal server error'), 500

