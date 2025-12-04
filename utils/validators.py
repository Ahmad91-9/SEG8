"""
Input validation utilities
"""
import re
from typing import Optional

def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_password(password: str) -> tuple[bool, Optional[str]]:
    """
    Validate password strength
    
    Requirements:
    - At least 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one number
    - At least one special character (!@#$%^&*)
    
    Returns:
        (is_valid, error_message)
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    if len(password) > 128:
        return False, "Password must be less than 128 characters"
    
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    
    if not re.search(r'[0-9]', password):
        return False, "Password must contain at least one number"
    
    if not re.search(r'[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\/?]', password):
        return False, "Password must contain at least one special character (!@#$%^&*)"
    
    return True, None

def validate_student_id(student_id: str) -> bool:
    """Validate student ID format (alphanumeric)"""
    return bool(re.match(r'^[a-zA-Z0-9]+$', student_id))

def validate_phone(phone: str) -> bool:
    """Validate phone number format"""
    # Allow digits, spaces, dashes, parentheses, plus sign
    pattern = r'^[\d\s\-\(\)\+]+$'
    return bool(re.match(pattern, phone)) and len(phone) >= 10

def sanitize_string(value: str, max_length: int = 500) -> str:
    """Sanitize string input"""
    if not value:
        return ''
    # Remove dangerous characters
    value = re.sub(r'[<>]', '', value)
    # Truncate if too long
    if len(value) > max_length:
        value = value[:max_length]
    return value.strip()

def is_safe_url(url: str) -> bool:
    """Check if URL is safe for redirect (prevents open redirect attacks)"""
    if not url:
        return False
    # Only allow relative URLs or same origin
    if url.startswith('/') or url.startswith('http://localhost') or url.startswith('https://localhost'):
        return True
    return False

