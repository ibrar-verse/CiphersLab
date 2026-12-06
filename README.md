# CipherQuest Lab

An interactive educational cryptography lab and puzzle game built from scratch in Python. Explore how classical and asymmetric ciphers work under the hood with step-by-step execution tracing (`TraceSteps`), or test your decryption skills in **Quest Mode**.

## Features

- **5 Cryptography Algorithms Built from Scratch:** No external crypto libraries—every cipher is implemented cleanly in Python with modular arithmetic, matrix math, and bit operations.
- **Step-by-Step Execution Tracing (`TraceSteps`):** Inspect every transformation (shifts, matrix multiplications mod 26, grid transpositions, XOR operations, and RSA modular exponentiation).
- **Lab Mode:** Interactive sandbox to encrypt and decrypt messages across all 5 ciphers, load preset examples, and step through execution traces.
- **Quest Mode:** Progressive 5-stage spy/analyst decryption challenge with a 3-tier hint system, scoring, and solution trace viewer.
- **Light & Dark Theme:** Clean, responsive web interface.

## Implemented Algorithms

| Cipher | Module | Key Highlights |
| :--- | :--- | :--- |
| **XOR Cipher** | `core/member_one_xor.py` | Bitwise symmetric encryption and decryption |
| **Hill Cipher** | `core/member_two_hill.py` | 2×2 & 3×3 matrix encryption, determinant & modular inverse mod 26 |
| **Columnar Transposition** | `core/member_three_col.py` | Keyword-ordered grid transposition with padding support |
| **Caesar Shift** | `core/member_four_caesar.py` | Modulo-26 letter shifting with case and punctuation preservation |
| **RSA Asymmetric Cipher** | `core/member_five_rsa.py` | Prime validation, key generation (`n`, `φ(n)`, `e`, `d`), and modular exponentiation |

## Project Structure

```text
cipherquest_lab/
├── core/
│   ├── alphabet_utils.py       # A-Z <-> 0-25 conversion helpers
│   ├── trace.py                # TraceSteps step-by-step logger
│   ├── member_one_xor.py       # XOR cipher
│   ├── member_two_hill.py      # Hill cipher (2x2 & 3x3)
│   ├── member_three_col.py     # Columnar transposition cipher
│   ├── member_four_caesar.py   # Caesar shift cipher
│   └── member_five_rsa.py      # RSA keygen, encrypt, decrypt
├── engine/
│   └── cipher_engine.py        # Unified dispatcher & input validation
├── game/
│   ├── levels.py               # Quest mission definitions
│   └── quest_manager.py        # Scoring, hints & verification
├── ui/
│   ├── app.py                  # Web server entry point
│   ├── templates/index.html    # Single-page web UI
│   └── static/                 # Stylesheets & frontend logic
├── run.py                      # Local development launcher
├── requirements.txt            # Python dependencies
└── vercel.json                 # Vercel deployment configuration