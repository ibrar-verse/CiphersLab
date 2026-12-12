LEVELS = [
    {
        "id": "polybius",
        "title": "Coordinates at the Gate",
        "cipher": "polybius",
        "briefing": "A field note was reduced to grid coordinates. Read the square and recover the location.",
        "comparison": "letters",
        "variants": [
            {
                "plaintext": "MEET AT THE NORTH GATE",
                "key_data": {},
                "key_clue": "Use the standard 5×5 square; J shares I, and / marks a space.",
                "hints": ["Each two-digit token is a row and column.", "Coordinates run from 1 to 5.", "Decode 32 15 15 44 / 11 44 / 44 23 15 / 33 34 42 44 23 / 22 11 44 15."],
            },
            {
                "plaintext": "SAFE HOUSE",
                "key_data": {},
                "key_clue": "The standard square omits J; a slash separates the two words.",
                "hints": ["Split the message into coordinate pairs.", "Read row first, then column; J shares I's square.", "Use the Cipher Reference grid to decode each pair."],
            },
        ],
    },
    {
        "id": "rail_fence",
        "title": "The Zig-Zag Dispatch",
        "cipher": "rail_fence",
        "briefing": "A short dispatch was written down the rails, then read across. Reconstruct the zig-zag.",
        "comparison": "letters",
        "variants": [
            {
                "plaintext": "MEET AT THE NORTH GATE",
                "key_data": {"rails": 3},
                "key_clue": "Three rails were used; spaces count as characters.",
                "hints": ["Write the ciphertext in a repeating down-and-up zig-zag.", "The pattern reaches the third rail before turning.", "Use 3 rails, preserving spaces."],
            },
            {
                "plaintext": "TAKE THE EAST ROAD",
                "key_data": {"rails": 4},
                "key_clue": "Four rails were used, including the spaces.",
                "hints": ["Rebuild a diagonal zig-zag across four rows.", "The rail sequence is 1, 2, 3, 4, 3, 2, then repeat.", "Decrypt with 4 rails."],
            },
        ],
    },
    {
        "id": "xor_fixed",
        "title": "The Fixed-Key Signal",
        "cipher": "xor_fixed",
        "briefing": "A radio burst is encoded as hexadecimal. Apply the lab's repeating fixed-key XOR.",
        "comparison": "letters",
        "variants": [
            {
                "plaintext": "CHECK THE EAST GATE",
                "key_data": {"key": "SECRETKEY"},
                "key_clue": "The fixed lab key is SECRETKEY; ciphertext is hexadecimal.",
                "hints": ["Convert each hex pair into one byte.", "XOR the bytes against the repeating key.", "Use the fixed key SECRETKEY."],
            },
            {
                "plaintext": "THE FILE IS SECURE",
                "key_data": {"key": "SECRETKEY"},
                "key_clue": "The fixed key is SECRETKEY and repeats from the first byte.",
                "hints": ["Hex pairs represent encoded bytes.", "The key restarts after its ninth byte.", "Use SECRETKEY to decrypt."],
            },
        ],
    },
    {
        "id": "nihilist",
        "title": "Nihilist Field Cipher",
        "cipher": "nihilist",
        "briefing": "Subtract the repeating keyword coordinates from the intercepted totals to recover the message.",
        "comparison": "letters",
        "variants": [
            {
                "plaintext": "MEET AT NOON",
                "key_data": {"key": "ORBIT", "square_key": "CIPHER"},
                "key_clue": "Cipher keyword: ORBIT. Square keyword: CIPHER. Spaces are removed before encoding.",
                "hints": ["Each total is plaintext coordinate + key coordinate.", "Use the CIPHER-keyed square and repeat ORBIT.", "Subtract each ORBIT coordinate from the corresponding total."],
            },
            {
                "plaintext": "SAFE HOUSE",
                "key_data": {"key": "LAMP", "square_key": "CIPHER"},
                "key_clue": "Cipher keyword: LAMP. Square keyword: CIPHER.",
                "hints": ["The ciphertext is a sequence of coordinate sums.", "The key cycles through L-A-M-P.", "Subtract each key coordinate using the CIPHER square."],
            },
        ],
    },
    {
        "id": "rsa",
        "title": "The RSA Intercept",
        "cipher": "rsa",
        "briefing": "Recover the private exponent from the small-prime clues, then decrypt the integer blocks.",
        "comparison": "letters",
        "variants": [
            {
                "plaintext": "SAFE HOUSE",
                "key_data": {"p": 61, "q": 53},
                "key_clue": "Educational RSA: p=61, q=53, e=7, n=3233. Cipher blocks encode ASCII characters.",
                "hints": ["Compute φ(n)=(p−1)(q−1).", "Find d such that 7d ≡ 1 (mod φ(n)).", "d=1783; decrypt every block with d and n=3233."],
            },
            {
                "plaintext": "MEET AT DAWN",
                "key_data": {"p": 61, "q": 53},
                "key_clue": "Public key e=7, n=3233; the primes are 61 and 53.",
                "hints": ["Factor n and compute its totient.", "The totient is 3120.", "Use private exponent d=1783 with modulus 3233."],
            },
        ],
    },
]
