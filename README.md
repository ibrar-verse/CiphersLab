# CipherQuest Lab

CipherQuest Lab is an interactive cryptography learning app. Lab Mode runs five educational ciphers through a single validated dispatcher and provides detailed `TraceSteps` output. Quest Mode turns the same implementations into a five-stage decryption challenge.

## Active ciphers

| Cipher | Core module | Notes |
| --- | --- | --- |
| **Polybius** | `core/member_two_polybius.py` | Standard 5×5 square; J maps to I and `/` represents spaces. |
| **Rail Fence** | `core/member_four_rail-fence.py` | Zig-zag transposition with a configurable rail count. |
| **Fixed-Key XOR** | `core/member_three_xor_fixed.py` | Repeating UTF-8 byte key; defaults to `SECRETKEY`; output is hexadecimal. |
| **Nihilist** | `core/member_one_nihlist.py` | Adds plaintext and repeating-key coordinates from a keyworded Polybius square. |
| **RSA** | `core/member_five_rsa.py` | Educational prime validation, key generation, and per-character modular exponentiation. |

RSA and the other ciphers here are for learning only; the small-key RSA and fixed-key XOR are not suitable for protecting real data.

## Architecture

- `core/` contains the cipher algorithms and the shared `TraceSteps` implementation.
- `engine/cipher_engine.py` validates input, routes cipher operations, and returns a consistent `{success, output, trace, error}` response.
- `game/levels.py` defines the ordered Polybius, Rail Fence, Fixed-Key XOR, Nihilist, and RSA missions. `game/quest_manager.py` generates and verifies challenges, manages hints and scoring, and builds solution traces from the engine.
- `ui/app.py` serves the FastAPI application and JSON APIs. `ui/templates/` and `ui/static/` provide the responsive browser interface.

## Run locally

Python 3.10 or later is recommended.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

Open <http://127.0.0.1:8000>. `python main.py` is also supported.

## Deploy to Vercel

1. Import the repository in Vercel and select the project root.
2. Keep the included `vercel.json` configuration, which routes requests to the FastAPI app in `ui/app.py`.
3. Deploy. The frontend and API are served by the same Python application; quest score and stage progress are mirrored in browser `localStorage` so the app can restore progress after a serverless instance is restarted.

Vercel's Python runtime and the local environment both resolve template and static assets relative to `Path(__file__).resolve().parent`.