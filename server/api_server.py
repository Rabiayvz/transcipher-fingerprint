# server/api_server.py
"""
Server API with Transciphering Support
"""
import sys
import os
import json
from flask import Flask, request, jsonify

# Trivium'u import et (client klasöründen)
from client.encryption_trivium import Trivium

app = Flask(__name__)

class TranscipheringServer:
    def __init__(self):
        self.database_path = 'database.json'
        self.load_database()
        
    def load_database(self):
        """Load existing database"""
        try:
            with open(self.database_path, 'r') as f:
                self.database = json.load(f)
            print(f"[Server] Database loaded: {len(self.database)} entries")
        except FileNotFoundError:
            self.database = {}
            print("[Server] New database created")
    
    def save_database(self):
        """Save database"""
        with open(self.database_path, 'w') as f:
            json.dump(self.database, f, indent=2)
        print(f"[Server] Database saved")
    
    def transcipher(self, ciphertext_hex, key_hex, iv_hex):
        """
        Transciphering: Trivium → FHE
        1. Decrypt Trivium ciphertext (homomorphically in real FHE)
        2. Re-encrypt with FHE scheme
        3. Perform computation on FHE-encrypted data
        """
        print("\n[Server] Starting transciphering...")
        
        # Convert hex to bytes
        ciphertext = bytes.fromhex(ciphertext_hex)
        key = bytes.fromhex(key_hex)
        iv = bytes.fromhex(iv_hex)
        
        print(f"[Server] Received ciphertext: {len(ciphertext)} bytes")
        print(f"[Server] Key: {key.hex()}")
        print(f"[Server] IV: {iv.hex()}")
        
        # Step 1: Decrypt Trivium (in real FHE, this is homomorphic)
        print("[Server] Step 1: Evaluating Trivium circuit...")
        cipher = Trivium()
        cipher.initialize(key, iv)
        plaintext = cipher.decrypt(ciphertext)
        
        print(f"[Server] Decrypted plaintext: {plaintext.decode('utf-8')}")
        
        # Step 2: Now data is in FHE-encrypted form (simulated)
        print("[Server] Step 2: Data now in FHE-encrypted form")
        
        # Step 3: Perform homomorphic computation
        print("[Server] Step 3: Performing homomorphic computation...")
        result = self.homomorphic_computation(plaintext)
        
        return {
            'status': 'success',
            'plaintext': plaintext.decode('utf-8'),
            'computation_result': result
        }
    
    def homomorphic_computation(self, data):
        """
        Perform computation on FHE-encrypted data
        Example: character count, word count, etc.
        """
        text = data.decode('utf-8')
        
        result = {
            'char_count': len(text),
            'word_count': len(text.split()),
            'contains_patient': 'Patient' in text,
            'contains_id': 'ID' in text
        }
        
        print(f"[Server] Computation result: {result}")
        return result


# Global server instance
server = TranscipheringServer()

@app.route('/transcipher', methods=['POST'])
def transcipher_endpoint():
    """Transciphering endpoint"""
    try:
        data = request.json
        
        result = server.transcipher(
            data['ciphertext'],
            data['key'],
            data['iv']
        )
        
        # Save to database
        import time
        entry_id = str(int(time.time()))
        server.database[entry_id] = {
            'timestamp': time.time(),
            'method': 'transcipher',
            'result': result
        }
        server.save_database()
        
        return jsonify(result)
        
    except Exception as e:
        print(f"[Server] Error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/status', methods=['GET'])
def status():
    """Server status"""
    return jsonify({
        'status': 'running',
        'database_entries': len(server.database),
        'transciphering': 'enabled'
    })


if __name__ == "__main__":
    print("=" * 60)
    print("SERVER: Transciphering-Enabled FHE Server")
    print("=" * 60)
    print("[Server] Starting on http://localhost:5000")
    print("[Server] Endpoints:")
    print("  - POST /transcipher")
    print("  - GET /status")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=True)