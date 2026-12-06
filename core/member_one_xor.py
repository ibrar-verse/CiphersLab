def xor_encrypt(plaintext, key):
    if not key:
        raise ValueError("Key should not be empty!")

    repeats = (len(plaintext) // len(key)) + 1
    aligned_key = (key * repeats)[:len(plaintext)]
    cipher_chars = []

    for p_char, k_char in zip(plaintext, aligned_key):
        xor_val = ord(p_char) ^ ord(k_char)
        cipher_chars.append(chr(xor_val))

    return "".join(cipher_chars)
def xor_decrypt(ciphertext, key):
    return xor_encrypt(ciphertext, key)