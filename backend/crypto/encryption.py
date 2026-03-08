"""
Gradient Encryption Module.

Provides RSA encryption for model gradients before transmission.
Converts gradient tensors to binary format, encrypts with RSA,
and returns base64-encoded ciphertext.
"""

import base64
import json
import pickle
import numpy as np
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes
from typing import Dict, Any


def serialize_gradients(gradients: Dict[str, Any]) -> bytes:
    """
    Serialize gradient dictionary to bytes using pickle (binary format).

    Pickle is 3-5x faster than JSON and produces smaller output.
    Direct serialization of numpy arrays (no conversion needed).

    Args:
        gradients: Dictionary mapping param names to gradient tensors or numpy arrays

    Returns:
        Serialized bytes representation
    """
    # Pickle can directly serialize numpy arrays and torch tensors
    # No need for conversion - just serialize as-is
    return pickle.dumps(gradients, protocol=pickle.HIGHEST_PROTOCOL)


def deserialize_gradients(data: bytes) -> Dict[str, np.ndarray]:
    """
    Deserialize gradient bytes back to dictionary of numpy arrays.

    Args:
        data: Serialized bytes

    Returns:
        Dictionary of numpy arrays
    """
    # Deserialize with pickle
    return pickle.loads(data)


def encrypt_gradients(gradients: Dict[str, Any], public_key) -> str:
    """
    Encrypt gradients using RSA public key.

    For large gradient tensors, we chunk them and encrypt each chunk separately.

    Args:
        gradients: Dictionary of gradient tensors
        public_key: RSA public key object

    Returns:
        Base64-encoded encrypted ciphertext
    """
    # Serialize gradients
    plaintext = serialize_gradients(gradients)

    # RSA can only encrypt data smaller than key size
    # For 2048-bit key, max plaintext is ~190 bytes
    # For larger data, we chunk and encrypt each chunk
    max_chunk_size = 190
    key_size = public_key.key_size // 8  # Convert bits to bytes
    max_chunk_size = key_size - 42  # Reserve space for OAEP padding

    chunks = [plaintext[i:i + max_chunk_size] for i in range(0, len(plaintext), max_chunk_size)]

    ciphertexts = []
    for chunk in chunks:
        ciphertext = public_key.encrypt(
            chunk,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        ciphertexts.append(ciphertext)

    # Combine all chunks and encode
    combined = b''.join(ciphertexts)
    return base64.b64encode(combined).decode('utf-8')


def decrypt_gradients(encrypted: str, private_key) -> Dict[str, np.ndarray]:
    """
    Decrypt RSA-encrypted gradients using private key.

    Args:
        encrypted: Base64-encoded ciphertext
        private_key: RSA private key object

    Returns:
        Dictionary of gradient numpy arrays
    """
    # Decode from base64
    combined = base64.b64decode(encrypted.encode('utf-8'))

    # Decrypt chunks
    key_size = private_key.key_size // 8
    chunk_size = key_size  # Each chunk is key_size bytes when encrypted

    plaintexts = []
    for i in range(0, len(combined), chunk_size):
        chunk = combined[i:i + chunk_size]
        plaintext = private_key.decrypt(
            chunk,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        plaintexts.append(plaintext)

    # Combine plaintext chunks
    combined_plaintext = b''.join(plaintexts)

    # Deserialize
    return deserialize_gradients(combined_plaintext)


def create_encryption_summary(
    original_size: int,
    encrypted_size: int,
    encryption_time: float
) -> Dict[str, Any]:
    """
    Create a summary of encryption statistics for visualization.

    Args:
        original_size: Size of plaintext in bytes
        encrypted_size: Size of ciphertext in bytes
        encryption_time: Time taken to encrypt in seconds

    Returns:
        Dictionary of summary statistics
    """
    return {
        "original_size_bytes": original_size,
        "encrypted_size_bytes": encrypted_size,
        "compression_ratio": original_size / encrypted_size if encrypted_size > 0 else 0,
        "encryption_time_ms": encryption_time * 1000,
        "is_readable": False,
        "appears_random": True
    }
