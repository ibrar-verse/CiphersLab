from core.alphabet_utils import letter_to_num, num_to_letter


def _build_polybius_grid(square_key="CIPHER"):
    seen = set()
    ordered = []

    for ch in (square_key + "ABCDEFGHIKLMNOPQRSTUVWXYZ").upper():
        if ch == "J":
            ch = "I"
        if "A" <= ch <= "Z" and ch != "J" and ch not in seen:
            seen.add(ch)
            ordered.append(ch)

    grid = []
    char_to_coord = {}
    for idx, ch in enumerate(ordered):
        r = (idx // 5) + 1
        c = (idx % 5) + 1
        coord = r * 10 + c
        char_to_coord[ch] = coord
        if idx % 5 == 0:
            grid.append([])
        grid[-1].append((ch, coord))

    char_to_coord["J"] = char_to_coord["I"]
    return grid, char_to_coord


def _coord_to_letter(coord, grid):
    r = (coord // 10) - 1
    c = (coord % 10) - 1
    if 0 <= r < 5 and 0 <= c < 5:
        return grid[r][c][0]
    return "?"


def nihilist_encrypt(plaintext, key, square_key="CIPHER", trace=None):
    cleaned_key = "".join(ch for ch in str(key).upper() if ch.isalpha())
    if not cleaned_key:
        raise ValueError("Nihilist key must contain at least one letter.")

    _, char_to_coord = _build_polybius_grid(square_key)
    letters = [ch.upper() for ch in plaintext if ch.isalpha()]

    if trace is not None:
        trace.add(
            "Nihilist Setup",
            f"Square key '{square_key.upper()}', cipher key '{cleaned_key}', letters={''.join(letters)}",
        )

    cipher_nums = []
    for i, ch in enumerate(letters):
        p_val = char_to_coord[ch]
        k_ch = cleaned_key[i % len(cleaned_key)]
        k_val = char_to_coord[k_ch]
        total = p_val + k_val
        cipher_nums.append(str(total))

        if trace is not None:
            trace.add(
                f"Encrypt '{ch}' with '{k_ch}'",
                f"P({ch})={p_val} + K({k_ch})={k_val} -> {total}",
            )

    result = " ".join(cipher_nums)
    if trace is not None:
        trace.add("Ciphertext Ready", f"Produced '{result}'")

    return result


def nihilist_decrypt(ciphertext, key, square_key="CIPHER", trace=None):
    cleaned_key = "".join(ch for ch in str(key).upper() if ch.isalpha())
    if not cleaned_key:
        raise ValueError("Nihilist key must contain at least one letter.")

    tokens = [tok for tok in str(ciphertext).replace(",", " ").split() if tok.strip()]
    if not tokens:
        raise ValueError("Nihilist ciphertext must contain numbers.")

    grid, char_to_coord = _build_polybius_grid(square_key)

    if trace is not None:
        trace.add(
            "Nihilist Decrypt Setup",
            f"Square key '{square_key.upper()}', cipher key '{cleaned_key}', tokens={tokens}",
        )

    plain_chars = []
    for i, tok in enumerate(tokens):
        c_val = int(tok)
        k_ch = cleaned_key[i % len(cleaned_key)]
        k_val = char_to_coord[k_ch]
        p_val = c_val - k_val
        ch = _coord_to_letter(p_val, grid)
        plain_chars.append(ch)

        if trace is not None:
            trace.add(
                f"Decrypt {c_val} with '{k_ch}'",
                f"{c_val} - K({k_ch})={k_val} -> coord {p_val} ('{ch}')",
            )

    result = "".join(plain_chars)
    if trace is not None:
        trace.add("Plaintext Ready", f"Produced '{result}'")

    return result