import importlib
import re

from core.member_five_rsa import generate_keys, is_prime, rsa_decrypt, rsa_encrypt
from core.member_one_nihlist import nihilist_decrypt, nihilist_encrypt
from core.member_three_xor_fixed import xor_fixed_decrypt, xor_fixed_encrypt
from core.member_two_polybius import polybius_decrypt, polybius_encrypt
from core.trace import TraceSteps

_rail_fence = importlib.import_module("core.member_four_rail-fence")
rail_fence_decrypt = _rail_fence.rail_fence_decrypt
rail_fence_encrypt = _rail_fence.rail_fence_encrypt


def _integer(value, name):
    if isinstance(value, bool):
        raise ValueError(f"{name} must be an integer.")
    if isinstance(value, int):
        return value
    if isinstance(value, str) and re.fullmatch(r"[+-]?\d+", value.strip()):
        return int(value.strip())
    raise ValueError(f"{name} must be an integer.")


def _settings(key_data):
    if key_data is None:
        return {}
    if isinstance(key_data, dict):
        return key_data
    if isinstance(key_data, (str, int)) and not isinstance(key_data, bool):
        return {"key": key_data}
    raise ValueError("Key data must be an object, string, or integer.")


def _keyword_is_valid(value):
    letters = "".join(char for char in value.upper() if char.isalpha())
    return bool(letters) and letters.isascii()


def _rsa_key(value, name):
    if isinstance(value, dict):
        value = [value.get("exponent"), value.get("modulus")]
    elif isinstance(value, str):
        value = re.split(r"[\s,]+", value.strip()) if value.strip() else []
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError(f"{name} must contain an exponent and modulus.")
    exponent = _integer(value[0], f"{name} exponent")
    modulus = _integer(value[1], f"{name} modulus")
    if exponent <= 0 or modulus <= 1:
        raise ValueError(f"{name} exponent and modulus must be positive.")
    return exponent, modulus


def _rsa_blocks(value):
    if isinstance(value, str):
        if not value.strip():
            return []
        values = re.split(r"[\s,]+", value.strip())
    elif isinstance(value, (list, tuple)):
        values = value
    else:
        raise ValueError("RSA ciphertext must be a list or comma-/space-separated integers.")
    return [_integer(block, "RSA ciphertext block") for block in values]


def _keys_from_primes(data, trace):
    if "p" not in data or "q" not in data:
        raise ValueError("Provide both prime values p and q.")
    p, q = _integer(data["p"], "p"), _integer(data["q"], "q")
    if not is_prime(p) or not is_prime(q):
        raise ValueError("Both p and q must be prime numbers.")
    return generate_keys(p, q, trace=trace)


def _run(cipher_name, mode, text, key_data, trace):
    aliases = {"xor": "xor_fixed", "rail-fence": "rail_fence"}
    cipher_name = aliases.get(cipher_name, cipher_name)
    if cipher_name not in {"nihilist", "polybius", "xor_fixed", "rail_fence", "rsa"}:
        raise ValueError("Unknown cipher. Choose Nihilist, Polybius, Fixed-Key XOR, Rail Fence, or RSA.")
    if mode not in {"encrypt", "decrypt"}:
        raise ValueError("Mode must be 'encrypt' or 'decrypt'.")
    if not isinstance(text, str):
        raise ValueError("Text must be a string.")

    data = _settings(key_data)
    if cipher_name == "nihilist":
        key = data.get("key")
        if not isinstance(key, str) or not key.strip():
            raise ValueError("Nihilist requires a keyword string.")
        if not _keyword_is_valid(key):
            raise ValueError("Nihilist keyword must contain ASCII letters only.")
        square_key = data.get("square_key", "CIPHER")
        if not isinstance(square_key, str) or not square_key.strip():
            raise ValueError("Nihilist square_key must be a non-empty string.")
        if not _keyword_is_valid(square_key):
            raise ValueError("Nihilist square keyword must contain ASCII letters only.")
        if any(char.isalpha() and not char.isascii() for char in text):
            raise ValueError("Nihilist input may contain ASCII letters only.")
        function = nihilist_encrypt if mode == "encrypt" else nihilist_decrypt
        result = function(text, key, square_key=square_key, trace=trace)
        if mode == "decrypt" and "?" in result:
            raise ValueError("Nihilist ciphertext contains a coordinate that does not match the key.")
        return result

    if cipher_name == "polybius":
        if mode == "encrypt" and any(char.isalpha() and not char.isascii() for char in text):
            raise ValueError("Polybius input may contain ASCII letters only.")
        function = polybius_encrypt if mode == "encrypt" else polybius_decrypt
        return function(text, trace=trace)

    if cipher_name == "xor_fixed":
        key = data.get("key")
        if key is not None and not isinstance(key, (str, int)):
            raise ValueError("Fixed-Key XOR key must be a string.")
        function = xor_fixed_encrypt if mode == "encrypt" else xor_fixed_decrypt
        return function(text, key=key, trace=trace)

    if cipher_name == "rail_fence":
        rails = _integer(data.get("rails"), "rails")
        if rails < 2:
            raise ValueError("Rail Fence requires at least 2 rails.")
        function = rail_fence_encrypt if mode == "encrypt" else rail_fence_decrypt
        return function(text, rails, trace=trace)

    if mode == "encrypt":
        if data.get("public_key") is not None:
            public_key = _rsa_key(data["public_key"], "RSA public key")
        elif "e" in data and "n" in data:
            public_key = _rsa_key([data["e"], data["n"]], "RSA public key")
        else:
            public_key, _ = _keys_from_primes(data, trace)
        return rsa_encrypt(text, public_key, trace=trace)

    if data.get("private_key") is not None:
        private_key = _rsa_key(data["private_key"], "RSA private key")
    elif "d" in data and "n" in data:
        private_key = _rsa_key([data["d"], data["n"]], "RSA private key")
    elif "p" in data and "q" in data:
        _, private_key = _keys_from_primes(data, trace)
    else:
        raise ValueError("RSA decryption requires private exponent d and modulus n, a private_key, or p and q.")
    return rsa_decrypt(_rsa_blocks(text), private_key, trace=trace)


def run_cipher(cipher_name, mode, text, key_data=None, enable_trace=True):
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
    except (ValueError, TypeError, OverflowError, UnicodeError) as error:
        return {
            "success": False,
            "output": None,
            "trace": trace.steps if trace is not None else [],
            "error": str(error),
        }


def generate_rsa_keys(p, q, enable_trace=True):
    trace = TraceSteps("rsa") if enable_trace else None
    try:
        p, q = _integer(p, "p"), _integer(q, "q")
        if not is_prime(p) or not is_prime(q):
            raise ValueError("Both p and q must be prime numbers.")
        public_key, private_key = generate_keys(p, q, trace=trace)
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
