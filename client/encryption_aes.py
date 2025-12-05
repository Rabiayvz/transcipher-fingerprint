import base64
from typing import Dict, Any

import numpy as np
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes


def encrypt_feature(feature: np.ndarray) -> Dict[str, Any]:
    feature = np.asarray(feature, dtype=np.float32)
    plaintext = feature.tobytes()

    key = get_random_bytes(16)  # AES-128
    cipher = AES.new(key, AES.MODE_EAX)
    ciphertext, tag = cipher.encrypt_and_digest(plaintext)

    return {
        "key_b64": base64.b64encode(key).decode("utf-8"),
        "nonce_b64": base64.b64encode(cipher.nonce).decode("utf-8"),
        "tag_b64": base64.b64encode(tag).decode("utf-8"),
        "ciphertext_b64": base64.b64encode(ciphertext).decode("utf-8"),
    }


def decrypt_feature(
    ciphertext_b64: str,
    nonce_b64: str,
    tag_b64: str,
    key_b64: str,
    shape,
    dtype: str = "float32",
) -> np.ndarray:

    key = base64.b64decode(key_b64.encode("utf-8"))
    nonce = base64.b64decode(nonce_b64.encode("utf-8"))
    tag = base64.b64decode(tag_b64.encode("utf-8"))
    ciphertext = base64.b64decode(ciphertext_b64.encode("utf-8"))

    cipher = AES.new(key, AES.MODE_EAX, nonce=nonce)
    plaintext = cipher.decrypt_and_verify(ciphertext, tag)

    arr = np.frombuffer(plaintext, dtype=np.dtype(dtype))
    arr = arr.reshape(tuple(shape))
    return arr
