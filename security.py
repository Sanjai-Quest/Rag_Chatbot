"""Security module for authentication, encryption, and content filtering."""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import hashlib
import secrets

from jose import JWTError, jwt
from passlib.context import CryptContext
from cryptography.fernet import Fernet
from better_profanity import profanity
from loguru import logger

from config import settings


# Initialize password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Initialize encryption
cipher_suite = Fernet(settings.encryption_key.encode())

# Initialize profanity filter
profanity.load_censor_words()


class SecurityManager:
    """Handles authentication, encryption, and content filtering."""
    
    def __init__(self):
        """Initialize security manager."""
        self.active_sessions: Dict[str, Dict[str, Any]] = {}
        logger.info("SecurityManager initialized")
    
    # ==================== Authentication ====================
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token."""
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
        
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify JWT token and return payload."""
        try:
            payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
            return payload
        except JWTError as e:
            logger.warning(f"Token verification failed: {e}")
            return None
    
    def generate_2fa_code(self) -> str:
        """Generate 6-digit 2FA code."""
        return str(secrets.randbelow(1000000)).zfill(6)
    
    def verify_2fa_code(self, session_id: str, provided_code: str) -> bool:
        """Verify 2FA code for a session."""
        if session_id not in self.active_sessions:
            logger.warning(f"Invalid session ID: {session_id}")
            return False
        
        session = self.active_sessions[session_id]
        stored_code = session.get("2fa_code")
        expiry = session.get("2fa_expiry")
        
        if not stored_code or not expiry:
            return False
        
        # Check if code expired (5 minutes validity)
        if datetime.utcnow() > expiry:
            logger.warning("2FA code expired")
            return False
        
        # Verify code
        if provided_code == stored_code:
            session["2fa_verified"] = True
            return True
        
        return False
    
    def create_session(self, user_id: str, require_2fa: bool = True) -> Dict[str, Any]:
        """Create a new user session."""
        session_id = secrets.token_urlsafe(32)
        
        session_data = {
            "session_id": session_id,
            "user_id": user_id,
            "created_at": datetime.utcnow(),
            "2fa_verified": not require_2fa
        }
        
        if require_2fa and settings.enable_2fa:
            code = self.generate_2fa_code()
            session_data["2fa_code"] = code
            session_data["2fa_expiry"] = datetime.utcnow() + timedelta(minutes=5)
            logger.info(f"Generated 2FA code for session {session_id}: {code}")
        
        self.active_sessions[session_id] = session_data
        
        return session_data
    
    def validate_session(self, session_id: str) -> bool:
        """Validate if session is active and 2FA verified."""
        if session_id not in self.active_sessions:
            return False
        
        session = self.active_sessions[session_id]
        
        # Check if 2FA is required and verified
        if settings.enable_2fa and not session.get("2fa_verified", False):
            return False
        
        return True
    
    # ==================== Encryption ====================
    
    def encrypt_data(self, data: str) -> str:
        """Encrypt sensitive data."""
        try:
            encrypted = cipher_suite.encrypt(data.encode())
            return encrypted.decode()
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise
    
    def decrypt_data(self, encrypted_data: str) -> str:
        """Decrypt sensitive data."""
        try:
            decrypted = cipher_suite.decrypt(encrypted_data.encode())
            return decrypted.decode()
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise
    
    def mask_sensitive_info(self, text: str) -> str:
        """Mask sensitive information like email, phone, etc."""
        import re
        
        # Mask email addresses
        text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', 
                     '***@***.***', text)
        
        # Mask phone numbers (various formats)
        text = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '***-***-****', text)
        text = re.sub(r'\b\d{10}\b', '**********', text)
        
        # Mask Aadhaar numbers (12 digits)
        text = re.sub(r'\b\d{4}\s?\d{4}\s?\d{4}\b', 'XXXX XXXX XXXX', text)
        
        # Mask PAN numbers
        text = re.sub(r'\b[A-Z]{5}\d{4}[A-Z]\b', 'XXXXX####X', text)
        
        return text
    
    # ==================== Content Filtering ====================
    
    def contains_profanity(self, text: str) -> bool:
        """Check if text contains profanity or inappropriate content."""
        return profanity.contains_profanity(text)
    
    def censor_profanity(self, text: str) -> str:
        """Censor profanity in text."""
        return profanity.censor(text)
    
    def filter_inappropriate_content(self, text: str) -> Dict[str, Any]:
        """Filter inappropriate content and return result."""
        is_inappropriate = self.contains_profanity(text)
        
        if is_inappropriate:
            logger.warning(f"Inappropriate content detected in query")
            censored_text = self.censor_profanity(text)
            return {
                "is_safe": False,
                "original_text": text,
                "filtered_text": censored_text,
                "message": "Your query contains inappropriate language. Please rephrase."
            }
        
        return {
            "is_safe": True,
            "original_text": text,
            "filtered_text": text,
            "message": None
        }
    
    # ==================== Audit Logging ====================
    
    def log_interaction(self, session_id: str, query: str, response: str, 
                       metadata: Optional[Dict[str, Any]] = None):
        """Log user interaction for audit purposes."""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "session_id": session_id,
            "query_hash": hashlib.sha256(query.encode()).hexdigest(),
            "response_length": len(response),
            "metadata": metadata or {}
        }
        
        logger.info(f"Interaction logged: {log_entry}")
        
        # In production, this would write to a secure audit log database
        # For now, we're using structured logging


# Global security manager instance
security_manager = SecurityManager()
