def _column_order(key):
    if not key:
        raise ValueError("Key must not be empty.")

    indexed = list(enumerate(key))
    sorted_pairs = sorted(indexed, key=lambda pair: (pair[1], pair[0]))
    return [orig_col for orig_col, _ in sorted_pairs]


def columnar_encrypt(plaintext, key, pad_char="X", trace=None):
    if not key:
        raise ValueError("Key must not be empty.")
    if len(pad_char) != 1:
        raise ValueError("pad_char must be a single character.")

    cols = len(key)
    order = _column_order(key)

    if not plaintext:
        if trace is not None:
            trace.add("Empty Input", "Plaintext is empty; returning ''.")
        return ""

    rows = []
    for i in range(0, len(plaintext), cols):
        row = list(plaintext[i : i + cols])
        if len(row) < cols:
            row.extend([pad_char] * (cols - len(row)))
        rows.append(row)

    if trace is not None:
        trace.add(
            "Build Grid",
            f"Key '{key}' gives column read order {order}; grid rows: {rows}",
        )

    cipher_chars = []
    for col_idx in order:
        col_letters = [row[col_idx] for row in rows]
        cipher_chars.extend(col_letters)

        if trace is not None:
            trace.add(
                f"Read Column {col_idx} ('{key[col_idx]}')",
                f"Extracted {col_letters} -> '{''.join(col_letters)}'",
            )

    result = "".join(cipher_chars)

    if trace is not None:
        trace.add("Ciphertext Ready", f"Combined columns into '{result}'")

    return result


def columnar_decrypt(ciphertext, key, pad_char="X", trace=None):
    if not key:
        raise ValueError("Key must not be empty.")

    cols = len(key)
    order = _column_order(key)

    if not ciphertext:
        if trace is not None:
            trace.add("Empty Input", "Ciphertext is empty; returning ''.")
        return ""

    total_len = len(ciphertext)
    num_rows = (total_len + cols - 1) // cols
    full_cols = total_len % cols

    col_lengths = []
    for c in range(cols):
        if full_cols == 0 or c < full_cols:
            col_lengths.append(num_rows)
        else:
            col_lengths.append(num_rows - 1)

    grid = [[""] * cols for _ in range(num_rows)]
    cursor = 0

    for col_idx in order:
        length = col_lengths[col_idx]
        chunk = ciphertext[cursor : cursor + length]
        cursor += length

        for r in range(length):
            grid[r][col_idx] = chunk[r]

        if trace is not None:
            trace.add(
                f"Fill Column {col_idx} ('{key[col_idx]}')",
                f"Placed '{chunk}' (length {length}) into column {col_idx}",
            )

    plain_chars = []
    for r, row in enumerate(grid):
        plain_chars.extend(row)
        if trace is not None:
            trace.add(f"Read Row {r}", f"Row {r} characters: {row}")

    result = "".join(plain_chars)

    if trace is not None:
        trace.add("Plaintext Ready", f"Recovered grid text '{result}'")

    return result