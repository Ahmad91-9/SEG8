"""
Authentication and authorization decorators
"""
from functools import wraps
from flask import session, redirect, url_for, request, jsonify
from typing import List, Optional

def login_required(roles: Optional[List[str]] = None):
    """
    Decorator to require login and optionally specific roles
    
    Args:
        roles: List of allowed roles (e.g., ['admin', 'manager'])
               If None, any logged-in user can access
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Check if user is logged in
            if 'user_id' not in session:
                if request.is_json or request.path.startswith('/api/'):
                    return jsonify({'error': 'Authentication required'}), 401
                return redirect(url_for('auth.login'))
            
            # Check role if specified
            if roles:
                user_role = session.get('role')
                if not user_role or user_role not in roles:
                    if request.is_json or request.path.startswith('/api/'):
                        return jsonify({'error': 'Insufficient permissions'}), 403
                    return redirect(url_for('pages.landing'))
            
            return func(*args, **kwargs)
        return wrapper
    return decorator

def get_current_user() -> Optional[dict]:
    """Get current user from session"""
    if 'user_id' not in session:
        return None
    
    return {
        'user_id': session.get('user_id'),
        'email': session.get('email'),
        'role': session.get('role'),
        'username': session.get('username'),
        'full_name': session.get('full_name')
    }

def is_authenticated() -> bool:
    """Check if user is authenticated"""
    return 'user_id' in session

def is_admin() -> bool:
    """Check if current user is admin"""
    return session.get('role') in ['admin', 'manager', 'organizer', 'staff']

def is_student() -> bool:
    """Check if current user is student"""
    return session.get('role') == 'student'

