DEFAULT_FIXED_KEY = "SECRETKEY"


def _normalize_fixed_key(key=None):
    if key is None or str(key).strip() == "":
        return DEFAULT_FIXED_KEY
    return str(key)


def xor_fixed_encrypt(plaintext, key=None, trace=None):
    active_key = _normalize_fixed_key(key)
    key_bytes = active_key.encode("utf-8")
    plain_bytes = plaintext.encode("utf-8")

    if trace is not None:
        trace.add(
            "Fixed-Key XOR Setup",
            f"Fixed key='{active_key}' ({len(key_bytes)} bytes), input length={len(plain_bytes)} bytes",
        )

    hex_chunks = []
    for idx, b in enumerate(plain_bytes):
        k = key_bytes[idx % len(key_bytes)]
        xored = b ^ k
        hex_val = f"{xored:02x}"
        hex_chunks.append(hex_val)

        if trace is not None:
            trace.add(
                f"Byte {idx + 1}",
                f"0x{b:02x} ('{chr(b) if 32 <= b < 127 else '?'}') XOR 0x{k:02x} ('{chr(k)}') = 0x{xored:02x}",
            )

    ciphertext = "".join(hex_chunks)
    if trace is not None:
        trace.add("Ciphertext Ready", f"Produced hex '{ciphertext}'")

    return ciphertext


def xor_fixed_decrypt(ciphertext, key=None, trace=None):
    active_key = _normalize_fixed_key(key)
    key_bytes = active_key.encode("utf-8")
    cleaned_hex = "".join(str(ciphertext).split())

    if len(cleaned_hex) % 2 != 0:
        raise ValueError("Hex ciphertext must have an even number of characters.")

    cipher_bytes = bytes.fromhex(cleaned_hex)

    if trace is not None:
        trace.add(
            "Fixed-Key XOR Decrypt Setup",
            f"Fixed key='{active_key}', decoding {len(cipher_bytes)} bytes",
        )

    out_bytes = bytearray()
    for idx, b in enumerate(cipher_bytes):
        k = key_bytes[idx % len(key_bytes)]
        plain_b = b ^ k
        out_bytes.append(plain_b)

        if trace is not None:
            trace.add(
                f"Byte {idx + 1}",
                f"0x{b:02x} XOR 0x{k:02x} ('{chr(k)}') = 0x{plain_b:02x} ('{chr(plain_b) if 32 <= plain_b < 127 else '?'}')",
            )

    plaintext = out_bytes.decode("utf-8", errors="replace")
    if trace is not None:
        trace.add("Plaintext Ready", f"Produced '{plaintext}'")

    return plaintext