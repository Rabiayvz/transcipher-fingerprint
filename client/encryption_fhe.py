# client/encryption_fhe.py
import base64
from typing import Tuple

import numpy as np
import tenseal as ts


def create_fhe_context() -> ts.Context:

    context = ts.context(
        ts.SCHEME_TYPE.CKKS,
        poly_modulus_degree=8192,
        coeff_mod_bit_sizes=[60, 40, 40, 60],
    )
    context.generate_galois_keys()
    context.global_scale = 2**40
    return context


def serialize_context_b64(context: ts.Context, include_secret: bool = True) -> str:

    ctx_bytes = context.serialize(
        save_public_key=True,
        save_secret_key=include_secret,
    )
    return base64.b64encode(ctx_bytes).decode("utf-8")


def deserialize_context_b64(b64_ctx: str) -> ts.Context:

    ctx_bytes = base64.b64decode(b64_ctx.encode("utf-8"))
    context = ts.context_from(ctx_bytes)
    return context


def fhe_encrypt_aes_key(context: ts.Context, aes_key_bytes: bytes) -> str:

    key_uint8 = np.frombuffer(aes_key_bytes, dtype=np.uint8)
    key_floats = key_uint8.astype(float).tolist()

    enc_vec = ts.ckks_vector(context, key_floats)
    serialized = enc_vec.serialize()
    return base64.b64encode(serialized).decode("utf-8")


def fhe_decrypt_aes_key(context: ts.Context, enc_key_b64: str) -> bytes:

    serialized = base64.b64decode(enc_key_b64.encode("utf-8"))
    enc_vec = ts.ckks_vector_from(context, serialized)

    key_floats = enc_vec.decrypt()
    key_uint8 = np.rint(key_floats).astype(np.uint8)

    key_bytes = key_uint8.tobytes()[:16]
    return key_bytes
