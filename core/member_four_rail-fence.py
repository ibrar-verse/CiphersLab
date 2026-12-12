def _rail_pattern(length, rails):
    pattern = []
    row = 0
    direction = 1

    for _ in range(length):
        pattern.append(row)
        if rails == 1:
            continue
        if row == 0:
            direction = 1
        elif row == rails - 1:
            direction = -1
        row += direction

    return pattern


def rail_fence_encrypt(plaintext, rails, trace=None):
    num_rails = int(rails)
    if num_rails < 2:
        raise ValueError("Rail Fence cipher requires at least 2 rails.")

    pattern = _rail_pattern(len(plaintext), num_rails)
    fence = [[] for _ in range(num_rails)]

    if trace is not None:
        trace.add(
            "Rail Fence Setup",
            f"Placing {len(plaintext)} characters across {num_rails} rails in zig-zag order",
        )

    for idx, ch in enumerate(plaintext):
        r = pattern[idx]
        fence[r].append(ch)
        if trace is not None:
            trace.add(f"Place '{ch}'", f"Index {idx} -> Rail {r + 1}")

    ciphertext = "".join("".join(row) for row in fence)
    if trace is not None:
        for r_idx, row in enumerate(fence):
            trace.add(f"Rail {r_idx + 1}", "".join(row) if row else "(empty)")
        trace.add("Ciphertext Ready", f"Read rails top-to-bottom -> '{ciphertext}'")

    return ciphertext


def rail_fence_decrypt(ciphertext, rails, trace=None):
    num_rails = int(rails)
    if num_rails < 2:
        raise ValueError("Rail Fence cipher requires at least 2 rails.")

    n = len(ciphertext)
    pattern = _rail_pattern(n, num_rails)
    counts = [pattern.count(r) for r in range(num_rails)]

    if trace is not None:
        trace.add(
            "Rail Fence Decrypt Setup",
            f"Reconstructing {n} characters across {num_rails} rails (counts per rail: {counts})",
        )

    rails_slices = []
    pos = 0
    for r in range(num_rails):
        cnt = counts[r]
        rails_slices.append(list(ciphertext[pos : pos + cnt]))
        pos += cnt

    pointers = [0] * num_rails
    decrypted = []
    for idx in range(n):
        r = pattern[idx]
        ch = rails_slices[r][pointers[r]]
        pointers[r] += 1
        decrypted.append(ch)

        if trace is not None:
            trace.add(f"Read Pos {idx}", f"From Rail {r + 1} -> '{ch}'")

    plaintext = "".join(decrypted)
    if trace is not None:
        trace.add("Plaintext Ready", f"Produced '{plaintext}'")

    return plaintext