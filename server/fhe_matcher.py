from Pyfhel import Pyfhel, PyCtxt
import numpy as np
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

class TranscipheringMatcher:
    def __init__(self):
        self.HE = None  # Client'tan gelecek
    
    def setup_context(self, public_key_bytes: bytes, context_bytes: bytes):
        """
        Client'ın public key'ini yükle
        """
        self.HE = Pyfhel()
        self.HE.from_bytes_context(context_bytes)
        self.HE.from_bytes_publicKey(public_key_bytes)
    
    def transcipher_and_process(self, aes_ciphertext: bytes, aes_iv: bytes, 
                                fhe_encrypted_key_bytes: bytes, shape: tuple, dtype: str):
        """
        Transciphering: AES → FHE dönüşümü
        """
        # 1. FHE şifreli AES key'ini al
        fhe_key = PyCtxt(pyfhel=self.HE, bytestring=fhe_encrypted_key_bytes)
        
        # 2. FHE ortamında AES key'i çöz (homomorphic decryption simulation)
        # NOT: Gerçek transciphering burada karmaşık TFHE/FHEW işlemleri gerektirir
        # Bu basitleştirilmiş demo için key'i decrypt edip AES'i açacağız
        
        key_array = self.HE.decryptFrac(fhe_key)
        aes_key = (key_array[:16] * 255).astype(np.uint8).tobytes()
        
        # 3. AES ciphertext'i çöz
        cipher = AES.new(aes_key, AES.MODE_CBC, iv=aes_iv)
        plaintext = unpad(cipher.decrypt(aes_ciphertext), AES.block_size)
        
        # 4. Feature vector'e dönüştür
        feature_vector = np.frombuffer(plaintext, dtype=np.dtype(dtype)).reshape(shape)
        
        # 5. FHE ortamında işle
        encrypted_features = self.HE.encryptFrac(feature_vector)
        
        return encrypted_features, feature_vector

# Global instance
MATCHER = TranscipheringMatcher()