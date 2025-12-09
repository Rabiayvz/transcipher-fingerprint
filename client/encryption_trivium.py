# client/encryption_trivium.py
"""
Trivium Stream Cipher Implementation
FHE-friendly cipher for transciphering
Shared between client and server
"""

class Trivium:
    def __init__(self):
        self.state = [0] * 288
        
    def initialize(self, key, iv):
        """
        Initialize Trivium with key and IV
        key: 80-bit (10 bytes or list of 80 bits)
        iv: 80-bit (10 bytes or list of 80 bits)
        """
        # Convert bytes to bits if necessary
        if isinstance(key, bytes):
            key = self._bytes_to_bits(key)
        if isinstance(iv, bytes):
            iv = self._bytes_to_bits(iv)
            
        # Pad or truncate to 80 bits
        key = (key + [0] * 80)[:80]
        iv = (iv + [0] * 80)[:80]
            
        # Load key into first 80 bits
        for i in range(80):
            self.state[i] = key[i]
            
        # Load IV into next 80 bits (positions 93-172)
        for i in range(80):
            self.state[93 + i] = iv[i]
            
        # Set last 3 bits to 1 (positions 285, 286, 287)
        self.state[285] = 1
        self.state[286] = 1
        self.state[287] = 1
        
        # Warm-up: run 4*288 = 1152 rounds without output
        for _ in range(1152):
            self._generate_keystream_bit()
    
    def _generate_keystream_bit(self):
        """Generate one bit of keystream and update state"""
        # Extract bits for output
        t1 = self.state[65] ^ self.state[92]
        t2 = self.state[161] ^ self.state[176]
        t3 = self.state[242] ^ self.state[287]
        
        # Output bit
        output_bit = t1 ^ t2 ^ t3
        
        # Nonlinear feedback (3 AND gates - FHE friendly!)
        t1 ^= (self.state[90] & self.state[91]) ^ self.state[170]
        t2 ^= (self.state[174] & self.state[175]) ^ self.state[263]
        t3 ^= (self.state[285] & self.state[286]) ^ self.state[68]
        
        # Update state (shift registers)
        new_state = [0] * 288
        
        # Shift register 1 (bits 0-92)
        new_state[0:92] = self.state[1:93]
        new_state[92] = t3
        
        # Shift register 2 (bits 93-176)
        new_state[93:176] = self.state[94:177]
        new_state[176] = t1
        
        # Shift register 3 (bits 177-287)
        new_state[177:287] = self.state[178:288]
        new_state[287] = t2
        
        self.state = new_state
        
        return output_bit
    
    def generate_keystream(self, length):
        """
        Generate keystream of specified length in bits
        Returns list of bits
        """
        keystream = []
        for _ in range(length):
            keystream.append(self._generate_keystream_bit())
        return keystream
    
    def encrypt(self, plaintext):
        """
        Encrypt plaintext (bytes or string)
        Returns ciphertext as bytes
        """
        if isinstance(plaintext, str):
            plaintext = plaintext.encode('utf-8')
            
        plaintext_bits = self._bytes_to_bits(plaintext)
        keystream = self.generate_keystream(len(plaintext_bits))
        
        # XOR plaintext with keystream
        ciphertext_bits = [p ^ k for p, k in zip(plaintext_bits, keystream)]
        
        return self._bits_to_bytes(ciphertext_bits)
    
    def decrypt(self, ciphertext):
        """
        Decrypt ciphertext (bytes)
        Returns plaintext as bytes
        (Same as encrypt for stream cipher)
        """
        if isinstance(ciphertext, str):
            ciphertext = ciphertext.encode('utf-8')
            
        ciphertext_bits = self._bytes_to_bits(ciphertext)
        keystream = self.generate_keystream(len(ciphertext_bits))
        
        # XOR ciphertext with keystream
        plaintext_bits = [c ^ k for c, k in zip(ciphertext_bits, keystream)]
        
        return self._bits_to_bytes(plaintext_bits)
    
    def _bytes_to_bits(self, data):
        """Convert bytes to list of bits (MSB first)"""
        bits = []
        for byte in data:
            for i in range(8):
                bits.append((byte >> (7 - i)) & 1)
        return bits
    
    def _bits_to_bytes(self, bits):
        """Convert list of bits to bytes"""
        # Pad to multiple of 8
        while len(bits) % 8 != 0:
            bits.append(0)
            
        bytes_array = bytearray()
        for i in range(0, len(bits), 8):
            byte = 0
            for j in range(8):
                byte = (byte << 1) | bits[i + j]
            bytes_array.append(byte)
            
        return bytes(bytes_array)


# Helper functions
def generate_key():
    """Generate random 80-bit key (10 bytes)"""
    import os
    return os.urandom(10)

def generate_iv():
    """Generate random 80-bit IV (10 bytes)"""
    import os
    return os.urandom(10)

def trivium_encrypt(plaintext, key, iv):
    """Convenience function to encrypt"""
    cipher = Trivium()
    cipher.initialize(key, iv)
    return cipher.encrypt(plaintext)

def trivium_decrypt(ciphertext, key, iv):
    """Convenience function to decrypt"""
    cipher = Trivium()
    cipher.initialize(key, iv)
    return cipher.decrypt(ciphertext)


if __name__ == "__main__":
    # Test
    print("Testing Trivium Implementation...")
    print("=" * 60)
    
    # Test with zero key/IV
    key = b'\x00' * 10
    iv = b'\x00' * 10
    plaintext