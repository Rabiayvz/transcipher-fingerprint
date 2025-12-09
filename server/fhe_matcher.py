from Pyfhel import Pyfhel, PyCtxt
import numpy as np
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

class TranscipheringMatcher:
    def __init__(self):
        self.HE = None
    
    def setup_context(self, public_key_bytes: bytes, context_bytes: bytes):

        self.HE = Pyfhel()
        self.HE.from_bytes_context(context_bytes)
        self.HE.from_bytes_publicKey(public_key_bytes)
    
    def transcipher_and_process(self, aes_ciphertext: bytes, aes_iv: bytes, 
                                fhe_encrypted_key_bytes: bytes, shape: tuple, dtype: str):

        fhe_key = PyCtxt(pyfhel=self.HE, bytestring=fhe_encrypted_key_bytes)

        key_array = self.HE.decryptFrac(fhe_key)
        aes_key = (key_array[:16] * 255).astype(np.uint8).tobytes()
        
        cipher = AES.new(aes_key, AES.MODE_CBC, iv=aes_iv)
        plaintext = unpad(cipher.decrypt(aes_ciphertext), AES.block_size)
        
        feature_vector = np.frombuffer(plaintext, dtype=np.dtype(dtype)).reshape(shape)
        
        encrypted_features = self.HE.encryptFrac(feature_vector)
        
        return encrypted_features, feature_vector

MATCHER = TranscipheringMatcher()