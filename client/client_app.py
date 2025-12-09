# client/client_app.py
"""
Client Application with Trivium Transciphering
"""
import sys
import os

# Trivium'u import et (aynı klasörde)
from encryption_trivium import Trivium, generate_key, generate_iv

class ClientApp:
    def __init__(self):
        self.trivium_key = None
        self.trivium_iv = None
        
    def setup_trivium(self):
        """Generate Trivium key and IV"""
        self.trivium_key = generate_key()  # 80-bit
        self.trivium_iv = generate_iv()    # 80-bit
        print(f"[Client] Trivium Key generated: {self.trivium_key.hex()}")
        print(f"[Client] Trivium IV generated: {self.trivium_iv.hex()}")
        
    def encrypt_with_trivium(self, plaintext):
        """
        Encrypt data with lightweight Trivium
        To be sent to server for transciphering
        """
        if isinstance(plaintext, str):
            plaintext = plaintext.encode('utf-8')
            
        cipher = Trivium()
        cipher.initialize(self.trivium_key, self.trivium_iv)
        ciphertext = cipher.encrypt(plaintext)
        
        print(f"[Client] Encrypted {len(plaintext)} bytes with Trivium")
        print(f"[Client] Ciphertext size: {len(ciphertext)} bytes")
        
        return ciphertext
    
    def prepare_transciphering_request(self, data):
        """
        Prepare data for transciphering on server
        Server will decrypt Trivium and re-encrypt with FHE
        """
        # Encrypt data with Trivium
        ciphertext = self.encrypt_with_trivium(data)
        
        # Prepare request
        request = {
            'method': 'transcipher',
            'ciphertext': ciphertext.hex(),
            'key': self.trivium_key.hex(),
            'iv': self.trivium_iv.hex(),
            'algorithm': 'trivium'
        }
        
        return request
    
    def send_to_server(self, request):
        """
        Send transciphering request to server
        (Bu kısmı mevcut API çağrınıza entegre edin)
        """
        import requests
        
        try:
            # Mevcut server URL'inizi kullanın
            response = requests.post(
                'http://localhost:5000/transcipher',
                json=request
            )
            return response.json()
        except Exception as e:
            print(f"[Client] Error: {e}")
            return None


# Standalone test
def test_client():
    print("=" * 60)
    print("CLIENT: Trivium Transciphering Test")
    print("=" * 60)
    
    client = ClientApp()
    
    # Setup
    client.setup_trivium()
    
    # Test data
    secret_data = "Sensitive medical record: Patient ID 12345"
    print(f"\n[Client] Original data: {secret_data}")
    
    # Encrypt with Trivium
    ciphertext = client.encrypt_with_trivium(secret_data)
    print(f"[Client] Ciphertext (hex): {ciphertext.hex()}")
    
    # Prepare request
    request = client.prepare_transciphering_request(secret_data)
    print(f"\n[Client] Request prepared:")
    print(f"  - Method: {request['method']}")
    print(f"  - Ciphertext length: {len(request['ciphertext'])} chars")
    print(f"  - Algorithm: {request['algorithm']}")
    
    # Simulate sending (save to file)
    import json
    with open('../data/client_request.json', 'w') as f:
        json.dump(request, f, indent=2)
    print(f"\n[Client] Request saved to data/client_request.json")
    print("=" * 60)


if __name__ == "__main__":
    test_client()