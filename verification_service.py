"""
Email verification service
"""
import random
import time
from typing import Dict, Optional
from utils.cache_helper import cache

class VerificationService:
    """Service for managing email verification codes"""
    
    CODE_LENGTH = 6
    CODE_TTL = 600  # 10 minutes
    
    @staticmethod
    def generate_code() -> str:
        """Generate 6-digit verification code"""
        return str(random.randint(100000, 999999))
    
    def store_code(self, email: str, code: str) -> None:
        """Store verification code with TTL"""
        cache_key = f"verification:{email}"
        cache.set(cache_key, {
            'code': code,
            'timestamp': time.time()
        }, ttl=self.CODE_TTL)
    
    def verify_code(self, email: str, code: str) -> bool:
        """Verify code for email"""
        cache_key = f"verification:{email}"
        stored = cache.get(cache_key)
        
        if not stored:
            return False
        
        if stored['code'] != code:
            return False
        
        # Check if expired
        if time.time() - stored['timestamp'] > self.CODE_TTL:
            cache.delete(cache_key)
            return False
        
        # Code is valid, delete it
        cache.delete(cache_key)
        return True
    
    def get_code(self, email: str) -> Optional[str]:
        """Get stored code for email (for testing)"""
        cache_key = f"verification:{email}"
        stored = cache.get(cache_key)
        if stored:
            return stored['code']
        return None

# Global instance
verification_service = VerificationService()

