import os
import base64
import hashlib
import platform
from typing import Optional, Dict, Any

try:
    from cryptography.fernet import Fernet
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False

class SecureStorage:
    """机器绑定的加密存储"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._key = self._derive_machine_key()
        self._cipher = Fernet(self._key) if CRYPTO_AVAILABLE else None
        self._machine_id = self._get_machine_id()
    
    def _get_machine_id(self) -> str:
        """获取机器唯一标识"""
        components = [
            platform.node(),
            platform.machine(),
            platform.processor(),
            platform.system(),
            platform.python_version()
        ]
        return hashlib.sha256("-".join(components).encode()).hexdigest()[:16]
    
    def _derive_machine_key(self) -> bytes:
        """从机器信息派生密钥"""
        if not CRYPTO_AVAILABLE:
            return b"fallback_key_please_install_cryptography"
        
        machine_info = (
            f"{platform.node()}-"
            f"{platform.machine()}-"
            f"{platform.processor()}-"
            f"{platform.system()}"
        )
        
        salt = hashlib.sha256(machine_info.encode()).digest()
        
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        
        return Fernet.generate_from_key(kdf.derive(b"nexus_secret_key_v1"))
    
    def encrypt(self, plaintext: str) -> str:
        """加密"""
        if not CRYPTO_AVAILABLE or not self._cipher:
            return plaintext
        
        encrypted = self._cipher.encrypt(plaintext.encode())
        return base64.urlsafe_b64encode(encrypted).decode()
    
    def decrypt(self, ciphertext: str) -> str:
        """解密"""
        if not CRYPTO_AVAILABLE or not self._cipher:
            return ciphertext
        
        try:
            encrypted = base64.urlsafe_b64decode(ciphertext.encode())
            decrypted = self._cipher.decrypt(encrypted)
            return decrypted.decode()
        except Exception:
            return ciphertext
    
    def is_available(self) -> bool:
        """检查加密功能是否可用"""
        return CRYPTO_AVAILABLE
    
    def get_machine_id(self) -> str:
        """获取机器ID"""
        return self._machine_id
    
    def verify_machine(self, stored_machine_id: str) -> bool:
        """验证机器ID是否匹配"""
        return stored_machine_id == self._machine_id


secure_storage = SecureStorage()
