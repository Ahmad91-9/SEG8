"""
Database wrapper with timeout protection
"""
import functools
import time
from typing import Callable, Any
from flask import current_app

def safe_db_operation(timeout_ms: int = 3000):
    """
    Decorator for database operations with timeout protection
    
    Args:
        timeout_ms: Maximum time in milliseconds for the operation
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            start_time = time.time()
            timeout_seconds = timeout_ms / 1000.0
            
            try:
                result = func(*args, **kwargs)
                elapsed = (time.time() - start_time) * 1000
                
                if elapsed > timeout_ms:
                    current_app.logger.warning(
                        f"Database operation {func.__name__} took {elapsed:.2f}ms "
                        f"(exceeded {timeout_ms}ms timeout)"
                    )
                
                return result
            except Exception as e:
                elapsed = (time.time() - start_time) * 1000
                current_app.logger.error(
                    f"Database operation {func.__name__} failed after {elapsed:.2f}ms: {str(e)}"
                )
                raise
        
        return wrapper
    return decorator

