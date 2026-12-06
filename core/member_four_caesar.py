from core.alphabet_utils import letter_to_num, num_to_letter


def caesar_encrypt(plaintext, shift, trace=None):
    normalized_shift = shift % 26

    if trace is not None:
        trace.add(
            "Normalize Shift",
            f"Raw shift {shift} -> effective shift {normalized_shift} (mod 26)",
        )

    result_chars = []

    for ch in plaintext:
        if ch.isalpha():
            is_upper = ch.isupper()
            base_num = letter_to_num(ch)
            shifted_num = (base_num + normalized_shift) % 26
            new_letter = num_to_letter(shifted_num)
            out_ch = new_letter if is_upper else new_letter.lower()
            result_chars.append(out_ch)

            if trace is not None:
                trace.add(
                    f"Shift '{ch}'",
                    f"{ch} ({base_num}) + {normalized_shift} mod 26 = {shifted_num} -> '{out_ch}'",
                )
        else:
            result_chars.append(ch)
            if trace is not None:
                trace.add(f"Keep '{ch}'", "Non-letter character kept unchanged")

    ciphertext = "".join(result_chars)

    if trace is not None:
        trace.add("Ciphertext Ready", f"Produced '{ciphertext}'")

    return ciphertext


def caesar_decrypt(ciphertext, shift, trace=None):
    if trace is not None:
        trace.add(
            "Decrypt Setup",
            f"Reversing shift {shift} by shifting by {-shift} (mod 26)",
        )
    return caesar_encrypt(ciphertext, -shift, trace=trace)