# api_server.py
import base64
import json
from pathlib import Path
from typing import Dict

import numpy as np
from Crypto.Cipher import AES
from flask import Flask, jsonify, request

from client.encryption_fhe import deserialize_context_b64, fhe_decrypt_aes_key

app = Flask(__name__)

DATA_DIR = Path(__file__).resolve().parent
DB_FILE = DATA_DIR / "database.json"


def load_db() -> Dict:
    if not DB_FILE.exists():
        DB_FILE.write_text("{}", encoding="utf-8")
        return {}

    content = DB_FILE.read_text(encoding="utf-8").strip()
    if not content:
        return {}

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        DB_FILE.write_text("{}", encoding="utf-8")
        return {}


def save_db(db: Dict) -> None:
    DB_FILE.write_text(json.dumps(db, indent=4), encoding="utf-8")

FHE_CONTEXT = None  # TenSEAL context
TEMPLATES: Dict[str, np.ndarray] = {}  # RAM içi cache: user_id -> feature vektörü


def transcipher_aes_decrypt(
    enc_aes_key_b64: str,
    nonce_b64: str,
    tag_b64: str,
    ciphertext_b64: str,
) -> bytes:

    global FHE_CONTEXT
    if FHE_CONTEXT is None:
        raise RuntimeError("FHE context not initialized. /setup çağrılmadı.")

    aes_key = fhe_decrypt_aes_key(FHE_CONTEXT, enc_aes_key_b64)

    nonce = base64.b64decode(nonce_b64.encode("utf-8"))
    tag = base64.b64decode(tag_b64.encode("utf-8"))
    ciphertext = base64.b64decode(ciphertext_b64.encode("utf-8"))

    cipher = AES.new(aes_key, AES.MODE_EAX, nonce=nonce)
    plaintext = cipher.decrypt_and_verify(ciphertext, tag)
    return plaintext


def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    v1 = vec1.astype(np.float32).flatten()
    v2 = vec2.astype(np.float32).flatten()
    denom = (np.linalg.norm(v1) * np.linalg.norm(v2)) + 1e-9
    return float(np.dot(v1, v2) / denom)


def load_templates_from_db():
    global TEMPLATES
    db = load_db()
    for user_id, rec in db.items():
        features = np.array(rec["features"], dtype=rec.get("dtype", "float32"))
        shape = tuple(rec["shape"])
        features = features.reshape(shape)
        TEMPLATES[user_id] = features
    print(f"DB'den {len(TEMPLATES)} template RAM'e yüklendi.")



@app.route("/setup", methods=["POST"])
def setup():

    data = request.get_json(force=True)
    if "public_context" not in data:
        return jsonify({"error": "public_context missing"}), 400

    print("/setup çağrısı alındı (context sunucuda kullanılmıyor).")
    return jsonify({"status": "ok"})


@app.route("/register", methods=["POST"])
def register():

    data = request.get_json(force=True)
    user_id = data.get("user_id")
    if not user_id:
        return jsonify({"error": "user_id missing"}), 400

    required_fields = [
        "ciphertext_b64",
        "nonce_b64",
        "tag_b64",
        "shape",
        "dtype",
    ]
    for f in required_fields:
        if f not in data:
            return jsonify({"error": f"missing field: {f}"}), 400

    db = load_db()
    db[user_id] = {
        "ciphertext_b64": data["ciphertext_b64"],
        "nonce_b64": data["nonce_b64"],
        "tag_b64": data["tag_b64"],
        "shape": data["shape"],
        "dtype": data["dtype"],
    }
    save_db(db)

    print(f"Kayıt tamamlandı (encrypted): {user_id}")
    return jsonify({"status": "registered", "user_id": user_id})


@app.route("/identify", methods=["POST"])
def identify():

    if FHE_CONTEXT is None:
        return jsonify({"error": "FHE context not initialized"}), 400
    if not TEMPLATES:
        return jsonify({"error": "no templates registered"}), 400

    data = request.get_json(force=True)
    required_fields = [
        "ciphertext_b64",
        "nonce_b64",
        "tag_b64",
        "enc_aes_key_b64",
        "shape",
        "dtype",
    ]
    for f in required_fields:
        if f not in data:
            return jsonify({"error": f"missing field: {f}"}), 400

    try:
        plaintext = transcipher_aes_decrypt(
            enc_aes_key_b64=data["enc_aes_key_b64"],
            nonce_b64=data["nonce_b64"],
            tag_b64=data["tag_b64"],
            ciphertext_b64=data["ciphertext_b64"],
        )

        shape = tuple(data["shape"])
        dtype = np.dtype(data["dtype"])
        probe_feat = np.frombuffer(plaintext, dtype=dtype).reshape(shape)
    except Exception as e:
        print("identify transciphering hatası:", e)
        return jsonify({"error": "transciphering failed", "detail": str(e)}), 500

    best_user = None
    best_score = -1.0
    for user_id, template in TEMPLATES.items():
        score = cosine_similarity(probe_feat, template)
        print(f"[MATCH LOG] user={user_id}, score={score:.4f}")
        if score > best_score:
            best_score = score
            best_user = user_id

    threshold = 0.97
    match = best_score >= threshold if best_user is not None else False

    return jsonify(
        {
            "best_user_id": best_user,
            "best_score": best_score,
            "match": match,
            "threshold": threshold,
        }
    )


@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "ok", "registered_users": list(TEMPLATES.keys())})


@app.route("/db", methods=["GET"])
def dump_db():
    db = load_db()
    return jsonify(db)


if __name__ == "__main__":
    print("AES + FHE DEMO SERVER")
    load_templates_from_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
