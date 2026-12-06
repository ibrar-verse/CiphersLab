import math
import re

from core.member_five_rsa import (
    generate_keys,
    rsa_decrypt,
    rsa_encrypt,
)
from core.member_four_caesar import caesar_decrypt, caesar_encrypt
from core.member_one_xor import xor_decrypt, xor_encrypt
from core.member_three_col import columnar_decrypt, columnar_encrypt
from core.member_two_hill import determinant_matrix, hill_decrypt, hill_encrypt
from core.trace import TraceSteps


def _integer(value, name):
    if isinstance(value, bool):
        raise ValueError(f"{name} must be an integer.")
    if isinstance(value, int):
        return value
    if isinstance(value, str) and re.fullmatch(r"[+-]?\d+", value.strip()):
        return int(value.strip())
    raise ValueError(f"{name} must be an integer.")


def _matrix_from_key(key_data):
    matrix = key_data.get("matrix", key_data) if isinstance(key_data, dict) else key_data
    if isinstance(matrix, str):
        try:
            import json

            matrix = json.loads(matrix)
        except (TypeError, ValueError):
            raise ValueError("Hill key must be a 2x2 or 3x3 integer matrix.") from None
    if not isinstance(matrix, (list, tuple)) or len(matrix) not in (2, 3):
        raise ValueError("Hill key must be a 2x2 or 3x3 integer matrix.")
    if any(not isinstance(row, (list, tuple)) or len(row) != len(matrix) for row in matrix):
        raise ValueError("Hill key must be a square 2x2 or 3x3 matrix.")
    if any(isinstance(value, bool) or not isinstance(value, int) for row in matrix for value in row):
        raise ValueError("Every Hill matrix entry must be an integer.")

    normalized = [list(row) for row in matrix]
    determinant = determinant_matrix(normalized) % 26
    if math.gcd(determinant, 26) != 1:
        raise ValueError(
            f"Hill key determinant is {determinant} modulo 26 and has no modular "
            "inverse. Choose a matrix whose determinant is coprime to 26."
        )
    return normalized


def _rsa_key(value, name):
    if isinstance(value, dict):
        value = [value.get("exponent"), value.get("modulus")]
    elif isinstance(value, str):
        parts = re.split(r"[\s,]+", value.strip())
        value = parts if all(parts) else []
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError(f"{name} must contain an exponent and modulus.")
    return _integer(value[0], f"{name} exponent"), _integer(value[1], f"{name} modulus")


def _rsa_blocks(value):
    if isinstance(value, str):
        if not value.strip():
            return []
        parts = re.split(r"[\s,]+", value.strip())
        if any(not part for part in parts):
            raise ValueError("RSA ciphertext must be comma- or space-separated integers.")
        values = parts
    elif isinstance(value, (list, tuple)):
        values = value
    else:
        raise ValueError("RSA ciphertext must be a list or comma-/space-separated integers.")
    return [_integer(block, "RSA ciphertext block") for block in values]


def _run(cipher_name, mode, text, key_data, trace):
    if cipher_name not in {"xor", "hill", "columnar", "caesar", "rsa"}:
        raise ValueError("Unknown cipher. Choose XOR, Hill, Columnar, Caesar, or RSA.")
    if mode not in {"encrypt", "decrypt"}:
        raise ValueError("Mode must be 'encrypt' or 'decrypt'.")
    if not isinstance(text, str):
        raise ValueError("Text must be a string.")
    if not isinstance(key_data, (dict, list, tuple, str, int)):
        raise ValueError("Key data must be a key value or an object of key settings.")

    if cipher_name == "xor":
        key = key_data.get("key") if isinstance(key_data, dict) else key_data
        if isinstance(key, bool) or not isinstance(key, (str, int)):
            raise ValueError("XOR key must be a non-empty string or integer.")
        key = str(key)
        if not key:
            raise ValueError("XOR key must not be empty.")
        result = xor_encrypt(text, key) if mode == "encrypt" else xor_decrypt(text, key)
        if trace is not None:
            aligned = (key * ((len(text) // len(key)) + 1))[: len(text)]
            trace.add("Repeat Key", f"Key '{key}' is repeated as '{aligned}'.")
            for index, (input_char, key_char, output_char) in enumerate(
                zip(text, aligned, result), start=1
            ):
                trace.add(
                    f"{mode.title()} Character {index}",
                    f"ord({input_char!r}) XOR ord({key_char!r}) = "
                    f"{ord(input_char) ^ ord(key_char)} -> {output_char!r}",
                )
        return result

    if cipher_name == "hill":
        matrix = _matrix_from_key(key_data)
        function = hill_encrypt if mode == "encrypt" else hill_decrypt
        return function(text, matrix, trace=trace)

    if cipher_name == "columnar":
        data = key_data if isinstance(key_data, dict) else {"key": key_data}
        key = data.get("key")
        if not isinstance(key, str) or not key:
            raise ValueError("Columnar key must be a non-empty keyword.")
        pad_char = data.get("pad_char", "X")
        if not isinstance(pad_char, str) or len(pad_char) != 1:
            raise ValueError("Columnar pad_char must be a single character.")
        function = columnar_encrypt if mode == "encrypt" else columnar_decrypt
        return function(text, key, pad_char=pad_char, trace=trace)

    if cipher_name == "caesar":
        shift = key_data.get("shift") if isinstance(key_data, dict) else key_data
        shift = _integer(shift, "Caesar shift")
        function = caesar_encrypt if mode == "encrypt" else caesar_decrypt
        return function(text, shift, trace=trace)

    data = key_data if isinstance(key_data, dict) else {}
    if mode == "encrypt":
        public_key = data.get("public_key")
        if public_key is None:
            if "p" not in data or "q" not in data:
                raise ValueError("RSA encryption requires a public_key or prime values p and q.")
            p, q = _integer(data["p"], "p"), _integer(data["q"], "q")
            public_key, _ = generate_keys(p, q, trace=trace)
        else:
            public_key = _rsa_key(public_key, "RSA public key")
        return rsa_encrypt(text, public_key, trace=trace)

    private_key = data.get("private_key")
    if private_key is None:
        if "p" not in data or "q" not in data:
            raise ValueError("RSA decryption requires a private_key or prime values p and q.")
        p, q = _integer(data["p"], "p"), _integer(data["q"], "q")
        _, private_key = generate_keys(p, q, trace=trace)
    else:
        private_key = _rsa_key(private_key, "RSA private key")
    return rsa_decrypt(_rsa_blocks(text), private_key, trace=trace)


def run_cipher(cipher_name, mode, text, key_data, enable_trace=True):
    normalized_name = cipher_name.lower().strip() if isinstance(cipher_name, str) else ""
    normalized_mode = mode.lower().strip() if isinstance(mode, str) else ""
    trace = TraceSteps(normalized_name or "cipher") if enable_trace else None
    try:
        output = _run(normalized_name, normalized_mode, text, key_data, trace)
        return {
            "success": True,
            "output": output,
            "trace": trace.steps if trace is not None else [],
            "error": None,
        }
    except (ValueError, TypeError, OverflowError) as error:
        return {
            "success": False,
            "output": None,
            "trace": trace.steps if trace is not None else [],
            "error": str(error),
        }


def generate_rsa_keys(p, q, enable_trace=True):
    trace = TraceSteps("rsa") if enable_trace else None
    try:
        public_key, private_key = generate_keys(_integer(p, "p"), _integer(q, "q"), trace=trace)
        return {
            "success": True,
            "public_key": list(public_key),
            "private_key": list(private_key),
            "trace": trace.steps if trace is not None else [],
            "error": None,
        }
    except (ValueError, TypeError, OverflowError) as error:
        return {
            "success": False,
            "public_key": None,
            "private_key": None,
            "trace": trace.steps if trace is not None else [],
            "error": str(error),
        }
