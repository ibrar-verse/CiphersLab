LEVELS = [
    {
        "id": "caesar",
        "title": "The Shifted Dispatch",
        "cipher": "caesar",
        "briefing": (
            "A field analyst intercepted a dispatch from the eastern station. "
            "Recover its meeting point before the courier arrives."
        ),
        "comparison": "exact",
        "variants": [
            {
                "plaintext": "Meet at the north gate.",
                "key_data": {"shift": 3},
                "key_clue": "The alphabet was rotated forward by a small number; punctuation stays unchanged.",
                "hints": [
                    "Each letter has been shifted by the same amount.",
                    "The shift is three places forward.",
                    "For decryption, move each letter back by 3.",
                ],
            },
            {
                "plaintext": "The signal is clear.",
                "key_data": {"shift": 5},
                "key_clue": "A short forward rotation was used; spaces and punctuation are untouched.",
                "hints": [
                    "Undo one fixed alphabet rotation.",
                    "The shift is five places forward.",
                    "For decryption, move each letter back by 5.",
                ],
            },
        ],
    },
    {
        "id": "columnar",
        "title": "Columns in the Archive",
        "cipher": "columnar",
        "briefing": (
            "A paper ledger was rearranged before it reached headquarters. "
            "Reassemble the message to identify the safe location."
        ),
        "comparison": "unpadded",
        "pad_char": "X",
        "variants": [
            {
                "plaintext": "MEET AT THE OLD STATION",
                "key_data": {"key": "ORBIT", "pad_char": "X"},
                "key_clue": "The five-letter keyword begins with O. Spaces occupy grid cells too.",
                "hints": [
                    "Write the message in rows under the keyword; columns are read alphabetically.",
                    "The keyword ends in T and contains the letters O, R, B, I, T.",
                    "The keyword is ORBIT.",
                ],
            },
            {
                "plaintext": "RENDEZVOUS AT SUNSET",
                "key_data": {"key": "LAMP", "pad_char": "X"},
                "key_clue": "The keyword has four letters and begins with L.",
                "hints": [
                    "The key letters determine the order in which columns are read.",
                    "The keyword ends in P and has A as its second letter.",
                    "The keyword is LAMP.",
                ],
            },
        ],
    },
    {
        "id": "xor",
        "title": "The Repeating Signal",
        "cipher": "xor",
        "briefing": (
            "A short radio burst contains a location report encoded with a "
            "repeating one-time-style key. Recover the analyst's note."
        ),
        "comparison": "exact",
        "variants": [
            {
                "plaintext": "CHECK THE EAST GATE",
                "key_data": {"key": "NOVA"},
                "key_clue": "The repeating key has four characters and starts with N.",
                "hints": [
                    "The same key characters repeat across the full message.",
                    "The key's second character is O and its last is A.",
                    "The key is NOVA.",
                ],
            },
            {
                "plaintext": "THE FILE IS SECURE",
                "key_data": {"key": "LENS"},
                "key_clue": "A four-character repeating key was used; its first character is L.",
                "hints": [
                    "XOR each intercepted character with the matching repeated key character.",
                    "The key ends with NS.",
                    "The key is LENS.",
                ],
            },
        ],
    },
    {
        "id": "hill",
        "title": "Matrix at the Checkpoint",
        "cipher": "hill",
        "briefing": (
            "An intercepted field note was transformed in fixed-size letter "
            "blocks. Decode it to reveal the rendezvous instruction."
        ),
        "comparison": "letters",
        "variants": [
            {
                "plaintext": "MEETATNOON",
                "key_data": {"matrix": [[3, 3], [2, 5]]},
                "key_clue": "A 2x2 invertible matrix was used; its determinant is 9 modulo 26.",
                "hints": [
                    "Convert letters to numbers A=0 through Z=25 and decrypt in pairs.",
                    "The first row of the key matrix is [3, 3].",
                    "Use the key matrix [[3, 3], [2, 5]].",
                ],
            },
            {
                "plaintext": "SAFEHOUSE",
                "key_data": {"matrix": [[3, 3], [2, 5]]},
                "key_clue": "A 2x2 invertible matrix was used; its determinant is 9 modulo 26.",
                "hints": [
                    "Convert letters to numbers A=0 through Z=25 and decrypt in pairs.",
                    "The first row of the key matrix is [3, 3].",
                    "Use the key matrix [[3, 3], [2, 5]].",
                ],
            },
        ],
    },
    {
        "id": "rsa",
        "title": "The Public-Key Intercept",
        "cipher": "rsa",
        "briefing": (
            "Headquarters recovered an RSA transmission. Use the public-key "
            "clues to reconstruct the private key and read the payload."
        ),
        "comparison": "exact",
        "variants": [
            {
                "plaintext": "SAFEHOUSE",
                "key_data": {"p": 61, "q": 53},
                "key_clue": "Public key: e=7, n=3233. The modulus is a product of two primes.",
                "hints": [
                    "Factor n, then compute phi(n)=(p-1)(q-1).",
                    "The prime factors are 61 and 53.",
                    "The private exponent is d=1783; decrypt each block with (d, 3233).",
                ],
            },
        ],
    },
]
