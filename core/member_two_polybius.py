POLYBIUS_SQUARE = [
    ["A", "B", "C", "D", "E"],
    ["F", "G", "H", "I", "K"],
    ["L", "M", "N", "O", "P"],
    ["Q", "R", "S", "T", "U"],
    ["V", "W", "X", "Y", "Z"],
]

CHAR_TO_PAIR = {}
PAIR_TO_CHAR = {}

for r_idx, row in enumerate(POLYBIUS_SQUARE):
    for c_idx, letter in enumerate(row):
        pair = f"{r_idx + 1}{c_idx + 1}"
        CHAR_TO_PAIR[letter] = pair
        PAIR_TO_CHAR[pair] = letter

CHAR_TO_PAIR["J"] = CHAR_TO_PAIR["I"]


def polybius_encrypt(plaintext, trace=None):
    if trace is not None:
        trace.add("Polybius Setup", "Using 5x5 grid (rows/cols 1-5, J mapped to I)")

    pairs = []
    for ch in plaintext.upper():
        if ch.isalpha():
            mapped = "I" if ch == "J" else ch
            pair = CHAR_TO_PAIR[mapped]
            pairs.append(pair)
            if trace is not None:
                trace.add(f"Encode '{ch}'", f"'{mapped}' -> {pair}")
        elif ch == " ":
            pairs.append("/")
            if trace is not None:
                trace.add("Word Separator", "Space -> '/'")

    ciphertext = " ".join(pairs)
    if trace is not None:
        trace.add("Ciphertext Ready", f"Produced '{ciphertext}'")

    return ciphertext


def polybius_decrypt(ciphertext, trace=None):
    tokens = [tok for tok in str(ciphertext).replace(",", " ").split() if tok.strip()]
    if not tokens:
        raise ValueError("Polybius ciphertext must contain 2-digit row/column pairs.")

    if trace is not None:
        trace.add("Polybius Decrypt Setup", f"Decoding tokens: {tokens}")

    chars = []
    for tok in tokens:
        if tok == "/":
            chars.append(" ")
            if trace is not None:
                trace.add("Word Separator", "'/' -> space")
            continue

        if len(tok) != 2 or tok not in PAIR_TO_CHAR:
            raise ValueError(f"Invalid Polybius coordinate '{tok}'. Expected digits 1-5.")

        ch = PAIR_TO_CHAR[tok]
        chars.append(ch)
        if trace is not None:
            trace.add(f"Decode {tok}", f"Row {tok[0]}, Col {tok[1]} -> '{ch}'")

    plaintext = "".join(chars)
    if trace is not None:
        trace.add("Plaintext Ready", f"Produced '{plaintext}'")

    return plaintext