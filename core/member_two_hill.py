import math

from core.alphabet_utils import letter_to_num, num_to_letter


def text_to_numbers(text):
    numbers = []
    for ch in text:
        if ch.isalpha():
            numbers.append(letter_to_num(ch))
    return numbers


def chunk_numbers(numbers, block_size, pad_value=23):
    if block_size < 1:
        raise ValueError("Block size must be at least 1.")

    chunks = []
    for i in range(0, len(numbers), block_size):
        block = numbers[i : i + block_size]
        if len(block) < block_size:
            block = block + [pad_value] * (block_size - len(block))
        chunks.append(block)

    return chunks


def multiply_matrix_vector(matrix, vector):
    if len(matrix) == 0 or len(matrix[0]) != len(vector):
        raise ValueError("Matrix columns must match vector length.")

    result = []
    for row in matrix:
        total = 0
        for m_val, v_val in zip(row, vector):
            total += m_val * v_val
        result.append(total % 26)

    return result


def mod_inverse(a, m=26):
    a = a % m
    if math.gcd(a, m) != 1:
        raise ValueError(f"No modular inverse for {a} modulo {m} (gcd != 1).")
    return pow(a, -1, m)


def determinant_matrix(matrix):
    n = len(matrix)
    if n == 2:
        return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]
    if n == 3:
        a, b, c = matrix[0]
        d, e, f = matrix[1]
        g, h, i = matrix[2]
        return (
            a * (e * i - f * h)
            - b * (d * i - f * g)
            + c * (d * h - e * g)
        )
    raise ValueError("Determinant helper supports 2x2 and 3x3 matrices.")


def invert_matrix_mod26(matrix):
    n = len(matrix)
    det = determinant_matrix(matrix) % 26
    det_inv = mod_inverse(det, 26)

    if n == 2:
        a, b = matrix[0]
        c, d = matrix[1]
        adj = [
            [d, -b],
            [-c, a],
        ]
    elif n == 3:
        adj = [[0] * 3 for _ in range(3)]
        for r in range(3):
            for c in range(3):
                sub = [
                    [matrix[i][j] for j in range(3) if j != c]
                    for i in range(3)
                    if i != r
                ]
                minor = sub[0][0] * sub[1][1] - sub[0][1] * sub[1][0]
                sign = 1 if (r + c) % 2 == 0 else -1
                adj[c][r] = sign * minor
    else:
        raise ValueError("Hill decryption supports 2x2 and 3x3 matrices.")

    return [[(adj[r][c] * det_inv) % 26 for c in range(n)] for r in range(n)]


def hill_encrypt(plaintext, key_matrix, trace=None):
    n = len(key_matrix)
    if n < 2 or any(len(row) != n for row in key_matrix):
        raise ValueError("Key matrix must be a square matrix of size 2x2 or larger.")

    numbers = text_to_numbers(plaintext)
    if not numbers:
        if trace is not None:
            trace.add("Empty Input", "No alphabetic characters found to encrypt.")
        return ""

    blocks = chunk_numbers(numbers, n)

    if trace is not None:
        trace.add(
            "Prepare Blocks",
            f"Letters '{plaintext}' -> {numbers} -> {n}-sized blocks {blocks}",
        )

    cipher_chars = []
    for block in blocks:
        enc_vec = multiply_matrix_vector(key_matrix, block)
        enc_letters = [num_to_letter(val) for val in enc_vec]
        cipher_chars.extend(enc_letters)

        if trace is not None:
            trace.add(
                f"Encrypt Block {block}",
                f"K * {block} (mod 26) = {enc_vec} -> '{''.join(enc_letters)}'",
            )

    result = "".join(cipher_chars)

    if trace is not None:
        trace.add("Ciphertext Ready", f"Final ciphertext: '{result}'")

    return result


def hill_decrypt(ciphertext, key_matrix, trace=None):
    n = len(key_matrix)
    if n not in (2, 3) or any(len(row) != n for row in key_matrix):
        raise ValueError("Key matrix must be a 2x2 or 3x3 square matrix.")

    numbers = text_to_numbers(ciphertext)
    if not numbers:
        if trace is not None:
            trace.add("Empty Input", "No alphabetic characters found to decrypt.")
        return ""

    blocks = chunk_numbers(numbers, n)
    inv_matrix = invert_matrix_mod26(key_matrix)

    if trace is not None:
        trace.add(
            "Inverse Key Matrix",
            f"Computed K^-1 mod 26 = {inv_matrix}; blocks = {blocks}",
        )

    plain_chars = []
    for block in blocks:
        dec_vec = multiply_matrix_vector(inv_matrix, block)
        dec_letters = [num_to_letter(val) for val in dec_vec]
        plain_chars.extend(dec_letters)

        if trace is not None:
            trace.add(
                f"Decrypt Block {block}",
                f"K^-1 * {block} (mod 26) = {dec_vec} -> '{''.join(dec_letters)}'",
            )

    result = "".join(plain_chars)

    if trace is not None:
        trace.add("Plaintext Ready", f"Recovered text: '{result}'")

    return result