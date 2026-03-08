"""
RSA Key Management for Federated Learning.

Handles generation, storage, and retrieval of server RSA keypair.
Clients use the server's public key to encrypt their gradient updates.
"""

import os
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend
from typing import Tuple


class KeyManager:
    """Manages RSA keypair generation and storage."""

    def __init__(self, key_dir: str = "backend/keys"):
        """
        Initialize key manager.

        Args:
            key_dir: directory to store/load keys
        """
        self.key_dir = Path(key_dir)
        self.key_dir.mkdir(parents=True, exist_ok=True)

        self.private_key_path = self.key_dir / "server_private.pem"
        self.public_key_path = self.key_dir / "server_public.pem"

    def generate_keypair(self, key_size: int = 2048) -> Tuple[bytes, bytes]:
        """
        Generate RSA keypair and save to disk.

        Args:
            key_size: RSA key size in bits (2048 or 4096)

        Returns:
            (private_key_bytes, public_key_bytes)
        """
        print(f"Generating RSA {key_size}-bit keypair...")

        # Generate private key
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=key_size,
            backend=default_backend()
        )

        # Extract public key
        public_key = private_key.public_key()

        # Serialize to PEM format
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption()
        )

        public_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )

        # Save to files
        with open(self.private_key_path, "wb") as f:
            f.write(private_pem)

        with open(self.public_key_path, "wb") as f:
            f.write(public_pem)

        print(f"Keys saved:")
        print(f"  Private: {self.private_key_path}")
        print(f"  Public:  {self.public_key_path}")

        return private_pem, public_pem

    def load_private_key(self):
        """Load private key from disk."""
        if not self.private_key_path.exists():
            raise FileNotFoundError(f"Private key not found at {self.private_key_path}")

        with open(self.private_key_path, "rb") as f:
            private_pem = f.read()

        private_key = serialization.load_pem_private_key(
            private_pem,
            password=None,
            backend=default_backend()
        )
        return private_key

    def load_public_key(self):
        """Load public key from disk."""
        if not self.public_key_path.exists():
            raise FileNotFoundError(f"Public key not found at {self.public_key_path}")

        with open(self.public_key_path, "rb") as f:
            public_pem = f.read()

        public_key = serialization.load_pem_public_key(
            public_pem,
            backend=default_backend()
        )
        return public_key

    def get_public_key_pem(self) -> bytes:
        """Get public key in PEM format (for distributing to clients)."""
        if not self.public_key_path.exists():
            raise FileNotFoundError(f"Public key not found. Generate keypair first.")

        with open(self.public_key_path, "rb") as f:
            return f.read()

    def ensure_keys_exist(self, key_size: int = 2048):
        """Generate keys if they don't already exist."""
        if not self.private_key_path.exists() or not self.public_key_path.exists():
            self.generate_keypair(key_size)
        else:
            print("Keys already exist, skipping generation.")


# Global key manager instance
_key_manager = None


def get_key_manager(key_dir: str = "backend/keys") -> KeyManager:
    """Get or create global key manager instance."""
    global _key_manager
    if _key_manager is None:
        _key_manager = KeyManager(key_dir)
    return _key_manager
