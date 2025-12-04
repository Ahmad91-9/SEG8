"""
Template helper functions for Jinja2
"""
from datetime import datetime
from flask import Flask

def format_datetime(value: str, format: str = '%Y-%m-%d %H:%M') -> str:
    """Format ISO datetime string"""
    try:
        dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
        return dt.strftime(format)
    except:
        return value

def format_date(value: str) -> str:
    """Format date only"""
    return format_datetime(value, '%Y-%m-%d')

def safe_get(dictionary: dict, key: str, default: str = '') -> str:
    """Safely get value from dictionary"""
    return dictionary.get(key, default)

def truncate(text: str, length: int = 100) -> str:
    """Truncate text to length"""
    if len(text) <= length:
        return text
    return text[:length] + '...'

def register_helpers(app: Flask):
    """Register template helpers with Flask app"""
    app.jinja_env.filters['format_datetime'] = format_datetime
    app.jinja_env.filters['format_date'] = format_date
    app.jinja_env.filters['truncate'] = truncate
    app.jinja_env.globals['safe_get'] = safe_get

