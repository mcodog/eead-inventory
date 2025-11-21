"""
Authentication utilities for EAAD Inventory System
Handles password hashing and verification
"""

import hashlib


def hash_password(password: str) -> str:
    """
    Hash a password using SHA-256
    Returns the hexadecimal hash string
    """
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash
    Returns True if the password matches
    """
    return hash_password(password) == hashed_password
