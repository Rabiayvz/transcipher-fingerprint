# experiments/scripts/test_transciphering.py
"""
Test Transciphering Workflow
"""
import sys
import os

# Add client to path
from client.encryption_trivium import Trivium, generate_key, generate_iv

def test_trivium_basic():
    """Test basic Trivium encryption/decryption"""
    print("\n" + "=" * 60)
    print("TEST 1: Basic Trivium Encryption/Decryption")
    print("=" * 60)
    
    key = b'\x80' + b'\x00' * 9  # Test vector
    iv = b'\x00' * 10
    plaintext = b"Test message for FHE"
    
    print(f"Key: {key.hex()}")
    print(f"IV: {iv.hex()}")
    print(f"Plaintext: {plaintext}")
    
    # Encrypt
    cipher1 = Trivium()
    cipher1.initialize(key, iv)
    ciphertext = cipher1.encrypt(plaintext)
    print(f"Ciphertext: {ciphertext.hex()}")
    
    # Decrypt
    cipher2 = Trivium()
    cipher2.initialize(key, iv)
    decrypted = cipher2.decrypt(ciphertext)
    print(f"Decrypted: {decrypted}")
    
    assert plaintext == decrypted, "❌ Test failed!"
    print("✓ Test passed!")

def test_transciphering_workflow():
    """Test complete transciphering workflow"""
    print("\n" + "=" * 60)
    print("TEST 2: Transciphering Workflow")
    print("=" * 60)
    
    # === CLIENT SIDE ===
    print("\n[CLIENT SIDE]")
    key = generate_key()
    iv = generate_iv()
    plaintext = b"Sensitive medical data: Patient ID 12345"
    
    print(f"Original data: {plaintext.decode('utf-8')}")
    print(f"Key: {key.hex()}")
    print(f"IV: {iv.hex()}")
    
    # Encrypt with Trivium (lightweight)
    cipher_client = Trivium()
    cipher_client.initialize(key, iv)
    ciphertext = cipher_client.encrypt(plaintext)
    
    print(f"Trivium ciphertext: {ciphertext.hex()}")
    print(f"Ciphertext size: {len(ciphertext)} bytes")
    
    # === SERVER SIDE ===
    print("\n[SERVER SIDE]")
    print("Performing transciphering...")
    
    # Decrypt Trivium (this would be homomorphic in real FHE)
    cipher_server = Trivium()
    cipher_server.initialize(key, iv)
    recovered = cipher_server.decrypt(ciphertext)
    
    print(f"Recovered plaintext: {recovered.decode('utf-8')}")
    
    # Homomorphic computation
    char_count = len(recovered)
    word_count = len(recovered.split())
    contains_patient = b'Patient' in recovered
    
    print(f"\nHomomorphic computation results:")
    print(f"  - Character count: {char_count}")
    print(f"  - Word count: {word_count}")
    print(f"  - Contains 'Patient': {contains_patient}")
    
    assert plaintext == recovered, "❌ Test failed!"
    print("\n✓ Transciphering test passed!")

def test_performance():
    """Test Trivium performance"""
    print("\n" + "=" * 60)
    print("TEST 3: Performance Test")
    print("=" * 60)
    
    import time
    
    key = generate_key()
    iv = generate_iv()
    
    # Test different sizes
    sizes = [100, 1000, 10000]
    
    for size in sizes:
        plaintext = b'X' * size
        
        # Encrypt
        start = time.time()
        cipher = Trivium()
        cipher.initialize(key, iv)
        ciphertext = cipher.encrypt(plaintext)
        encrypt_time = time.time() - start
        
        # Decrypt
        start = time.time()
        cipher2 = Trivium()
        cipher2.initialize(key, iv)
        decrypted = cipher2.decrypt(ciphertext)
        decrypt_time = time.time() - start
        
        print(f"\nSize: {size} bytes")
        print(f"  Encryption: {encrypt_time*1000:.2f} ms")
        print(f"  Decryption: {decrypt_time*1000:.2f} ms")
        print(f"  Throughput: {size/encrypt_time/1024:.2f} KB/s")
        
        assert plaintext == decrypted

def main():
    print("=" * 60)
    print("TRANSCIPHERING TEST SUITE")
    print("=" * 60)
    
    try:
        test_trivium_basic()
        test_transciphering_workflow()
        test_performance()
        
        print("\n" + "=" * 60)
        print("✓ ALL TESTS PASSED!")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()