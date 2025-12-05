import os
from pathlib import Path

import numpy as np
import requests

from client.feature_extraction import extract_features
from client.encryption_aes import encrypt_feature, decrypt_feature
from client.encryption_fhe import (
    create_fhe_context,
    serialize_context_b64,
)

SERVER_URL = "http://127.0.0.1:5000"

REGISTER_IMAGE = "data/raw/DB1_B/101_1.tif"
QUERY_IMAGE_SAME = "data/raw/DB1_B/101_1.tif"
QUERY_IMAGE_DIFF = "data/raw/DB1_B/105_1.tif"

AES_KEYS = {}  # user_id -> key_b64


def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    v1 = vec1.astype(np.float32).flatten()
    v2 = vec2.astype(np.float32).flatten()
    denom = (np.linalg.norm(v1) * np.linalg.norm(v2)) + 1e-9
    return float(np.dot(v1, v2) / denom)


def register_user(user_id: str, image_path: str):
    print(f"Register için feature çıkarılıyor: {image_path}")
    feat = extract_features(image_path)

    print("AES ile şifreleniyor...")
    enc = encrypt_feature(feat)

    AES_KEYS[user_id] = enc["key_b64"]

    payload = {
        "user_id": user_id,
        "ciphertext_b64": enc["ciphertext_b64"],
        "nonce_b64": enc["nonce_b64"],
        "tag_b64": enc["tag_b64"],
        "shape": list(feat.shape),
        "dtype": str(feat.dtype),
    }

    print("/register endpoint'ine gönderiliyor...")
    r = requests.post(f"{SERVER_URL}/register", json=payload)
    print("➡ Status:", r.status_code)
    try:
        print("➡ Response JSON:", r.json())
    except Exception:
        print("➡ Response text:", r.text)
    print()


def identify_probe(image_path: str):

    print(f"Identify için feature çıkarılıyor: {image_path}")
    probe_feat = extract_features(image_path)

    print("Sunucudan şifreli template'ler çekiliyor (/db)...")
    r = requests.get(f"{SERVER_URL}/db")
    if r.status_code != 200:
        print("/db isteği başarısız:", r.status_code, r.text)
        return

    db = r.json()  # {user_id: {ciphertext_b64, nonce_b64, tag_b64, shape, dtype}, ...}
    if not db:
        print("Sunucuda kayıtlı template yok.")
        return

    best_user = None
    best_score = -1.0

    for user_id, rec in db.items():
        key_b64 = AES_KEYS.get(user_id)
        if not key_b64:
            print(f"AES key bulunamadı, kullanıcı atlanıyor: {user_id}")
            continue

        try:
            template_feat = decrypt_feature(
                ciphertext_b64=rec["ciphertext_b64"],
                nonce_b64=rec["nonce_b64"],
                tag_b64=rec["tag_b64"],
                key_b64=key_b64,
                shape=rec["shape"],
                dtype=rec.get("dtype", "float32"),
            )
        except Exception as e:
            print(f"Template decrypt hatası (user={user_id}):", e)
            continue

        score = cosine_similarity(probe_feat, template_feat)
        print(f"[CLIENT MATCH LOG] user={user_id}, score={score:.4f}")

        if score > best_score:
            best_score = score
            best_user = user_id

    if best_user is None:
        print("Hiçbir kullanıcı için skor hesaplanamadı.")
        return

    threshold = 0.97
    match = best_score >= threshold

    print("\n=== CLIENT-SIDE IDENTIFY SONUCU ===")
    print("Best user:", best_user)
    print("Best score:", best_score)
    print("Threshold:", threshold)
    print("Match:", match)
    print("===================================\n")


if __name__ == "__main__":
    print("FHE context oluşturuluyor...")
    fhe_ctx = create_fhe_context()
    ctx_b64 = serialize_context_b64(fhe_ctx, include_secret=False)

    print("/setup endpoint'ine public context gönderiliyor (secret yok)...")
    r_setup = requests.post(f"{SERVER_URL}/setup", json={"public_context": ctx_b64})
    print("➡ Setup status:", r_setup.status_code)
    try:
        print("➡ Setup JSON:", r_setup.json())
    except Exception:
        print("➡ Setup text:", r_setup.text)

    print("\n=== 1) Kullanıcı kayıt (user1) ===")
    register_user("user1", REGISTER_IMAGE)

    print("=== 2) Aynı kişiden gelen probe ile test (CLIENT-SIDE) ===")
    identify_probe(QUERY_IMAGE_SAME)

    print("=== 3) Farklı kişiden gelen probe ile test (CLIENT-SIDE) ===")
    identify_probe(QUERY_IMAGE_DIFF)
