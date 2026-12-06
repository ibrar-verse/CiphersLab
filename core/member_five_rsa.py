import math


def is_prime(n):
    if n <= 1:
        return False
    if n <= 3:
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


def generate_keys(p, q, trace=None):
    if not (is_prime(p) and is_prime(q)):
        raise ValueError("Both p and q must be prime numbers.")
    if p == q:
        raise ValueError("p and q should be distinct primes.")

    n = p * q
    phi = (p - 1) * (q - 1)

    if trace is not None:
        trace.add(
            "Modulus & Totient",
            f"p={p}, q={q} -> n = p*q = {n}, phi(n) = (p-1)*(q-1) = {phi}",
        )

    e = None
    for candidate in range(3, phi, 2):
        if math.gcd(candidate, phi) == 1:
            e = candidate
            break

    if e is None:
        raise ValueError("Could not find a valid public exponent e.")

    d = pow(e, -1, phi)

    if trace is not None:
        trace.add(
            "Exponents e & d",
            f"Chosen e={e} (gcd(e, phi)=1), private d={d} where (d*e) mod {phi} = {(d * e) % phi}",
        )

    return (e, n), (d, n)


def rsa_encrypt_num(message_num, public_key):
    e, n = public_key
    if not (0 <= message_num < n):
        raise ValueError(f"Message block {message_num} must satisfy 0 <= m < {n}.")
    return pow(message_num, e, n)


def rsa_decrypt_num(cipher_num, private_key):
    d, n = private_key
    if not (0 <= cipher_num < n):
        raise ValueError(f"Cipher block {cipher_num} must satisfy 0 <= c < {n}.")
    return pow(cipher_num, d, n)


def rsa_encrypt(plaintext, public_key, trace=None):
    e, n = public_key
    if n <= 127:
        raise ValueError("Modulus n must be > 127 to encode ASCII characters safely.")

    if not plaintext:
        if trace is not None:
            trace.add("Empty Input", "Plaintext is empty; returning [].")
        return []

    cipher_blocks = []
    for ch in plaintext:
        m = ord(ch)
        c = rsa_encrypt_num(m, public_key)
        cipher_blocks.append(c)

        if trace is not None:
            trace.add(
                f"Encrypt '{ch}'",
                f"ord('{ch}')={m} -> c = {m}^{e} mod {n} = {c}",
            )

    if trace is not None:
        trace.add("Cipher Blocks Ready", f"Encrypted blocks: {cipher_blocks}")

    return cipher_blocks


def rsa_decrypt(cipher_blocks, private_key, trace=None):
    d, n = private_key
    if not cipher_blocks:
        if trace is not None:
            trace.add("Empty Input", "No cipher blocks to decrypt; returning ''.")
        return ""

    chars = []
    for c in cipher_blocks:
        m = rsa_decrypt_num(c, private_key)
        ch = chr(m)
        chars.append(ch)

        if trace is not None:
            trace.add(
                f"Decrypt Block {c}",
                f"c={c} -> m = {c}^{d} mod {n} = {m} -> '{ch}'",
            )

    result = "".join(chars)

    if trace is not None:
        trace.add("Plaintext Ready", f"Recovered text: '{result}'")

    return result