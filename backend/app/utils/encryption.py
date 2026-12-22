"""
Encryption of sensitive data at rest

Fernet (AES-128-CBC with HMAC-SHA256). Fails closed: without a valid key,
nothing is written in plain text and nothing is read.
"""

import json
import logging
from typing import Optional

from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy import Text
from sqlalchemy.types import TypeDecorator

from backend.config import ENCRYPTION_KEY

logger = logging.getLogger(__name__)

# Marks encrypted values, and leaves room for another format later
PREFIX = "enc:v1:"


class EncryptionError(Exception):
    """The value could not be encrypted or decrypted"""


class EncryptionManager:
    """Encrypts and decrypts text with one key"""

    def __init__(self, encryption_key: Optional[str] = None):
        key = ENCRYPTION_KEY if encryption_key is None else encryption_key
        self.cipher = None
        if key:
            try:
                self.cipher = Fernet(key.encode())
            except ValueError:
                logger.error("ENCRYPTION_KEY is not a valid Fernet key")

    @property
    def is_ready(self) -> bool:
        return self.cipher is not None

    def encrypt(self, data: str) -> str:
        if not self.cipher:
            raise EncryptionError("ENCRYPTION_KEY is not configured")
        return PREFIX + self.cipher.encrypt(data.encode()).decode()

    def decrypt(self, encrypted_data: str) -> str:
        if not self.cipher:
            raise EncryptionError("ENCRYPTION_KEY is not configured")
        if not encrypted_data.startswith(PREFIX):
            raise EncryptionError(
                "Unencrypted value found: run backend.scripts.encrypt_existing_data"
            )
        try:
            return self.cipher.decrypt(encrypted_data[len(PREFIX):].encode()).decode()
        except InvalidToken as e:
            raise EncryptionError("ENCRYPTION_KEY does not match the stored data") from e


encryption_manager = EncryptionManager()


class Encrypted(TypeDecorator):
    """
    Column that stores any JSON-compatible value encrypted

    Values cannot be filtered or sorted in SQL.
    """

    impl = Text
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        return encryption_manager.encrypt(json.dumps(value))

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        return json.loads(encryption_manager.decrypt(value))


def require_encryption() -> None:
    """FastAPI dependency for endpoints that read or write encrypted data"""
    if not encryption_manager.is_ready:
        raise EncryptionError("ENCRYPTION_KEY is not configured")
