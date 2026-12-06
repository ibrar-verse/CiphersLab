import random
import re
import uuid

from engine.cipher_engine import generate_rsa_keys, run_cipher
from game.levels import LEVELS


HINT_PENALTIES = (5, 10, 15)
BASE_POINTS = 100


def _ciphertext_text(ciphertext):
    if isinstance(ciphertext, list):
        return ", ".join(str(block) for block in ciphertext)
    return ciphertext


def _normalize_answer(answer, comparison, pad_char="X"):
    value = answer.strip()
    if comparison == "letters":
        value = "".join(char for char in value.upper() if char.isalpha())
        return value.rstrip(pad_char.upper())
    if comparison == "unpadded":
        value = re.sub(r"\s+", "", value).upper()
        return value.rstrip(pad_char.upper())
    return value.casefold()


class QuestManager:
    def __init__(self):
        self._players = {}

    def start(self, player_id):
        self._validate_player_id(player_id)
        if player_id not in self._players:
            self._players[player_id] = {
                "level_index": 0,
                "score": 0,
                "streak": 0,
                "challenge": self._make_challenge(0),
                "completed": False,
                "bonus": None,
            }
        return self._public_state(player_id)

    def reset(self, player_id):
        self._validate_player_id(player_id)
        self._players[player_id] = {
            "level_index": 0,
            "score": 0,
            "streak": 0,
            "challenge": self._make_challenge(0),
            "completed": False,
            "bonus": None,
        }
        return self._public_state(player_id)

    @staticmethod
    def _validate_player_id(player_id):
        if not isinstance(player_id, str) or not player_id.strip() or len(player_id) > 100:
            raise ValueError("A valid player_id is required.")

    def hint(self, player_id):
        player = self._player(player_id)
        return self._request_hint(player, player["challenge"])

    def hint_bonus(self, player_id):
        player = self._player(player_id)
        if player["bonus"] is None:
            raise ValueError("Generate a bonus challenge first.")
        return self._request_hint(player, player["bonus"])

    @staticmethod
    def _request_hint(player, challenge):
        if challenge["solved"]:
            raise ValueError("This mission is already solved.")
        hint_index = challenge["hints_used"]
        if hint_index >= len(challenge["hints"]):
            raise ValueError("All hints for this mission have been used.")
        challenge["hints_used"] += 1
        penalty = HINT_PENALTIES[hint_index]
        challenge["hint_penalty"] += penalty
        return {
            "hint": challenge["hints"][hint_index],
            "tier": hint_index + 1,
            "penalty": penalty,
            "hints_remaining": len(challenge["hints"]) - challenge["hints_used"],
            "score": player["score"],
        }

    def verify(self, player_id, answer):
        player = self._player(player_id)
        return self._verify(player, player["challenge"], answer)

    def verify_bonus(self, player_id, answer):
        player = self._player(player_id)
        if player["bonus"] is None:
            raise ValueError("Generate a bonus challenge first.")
        return self._verify(player, player["bonus"], answer)

    @staticmethod
    def _verify(player, challenge, answer):
        if not isinstance(answer, str):
            raise ValueError("Answer must be a string.")
        if challenge["solved"]:
            return {
                "correct": True,
                "already_solved": True,
                "points_awarded": 0,
                "score": player["score"],
                "streak": player["streak"],
            }

        expected = _normalize_answer(
            challenge["plaintext"], challenge["comparison"], challenge["pad_char"]
        )
        submitted = _normalize_answer(answer, challenge["comparison"], challenge["pad_char"])
        if expected != submitted:
            player["streak"] = 0
            return {
                "correct": False,
                "already_solved": False,
                "points_awarded": 0,
                "score": player["score"],
                "streak": player["streak"],
            }

        challenge["solved"] = True
        points = max(
            0,
            BASE_POINTS
            + min(player["streak"] * 10, 50)
            + (25 if challenge["hints_used"] == 0 else 0)
            - challenge["hint_penalty"],
        )
        player["score"] += points
        player["streak"] += 1
        return {
            "correct": True,
            "already_solved": False,
            "points_awarded": points,
            "score": player["score"],
            "streak": player["streak"],
        }

    def solution(self, player_id):
        player = self._player(player_id)
        return self._solution(player["challenge"])

    def solution_bonus(self, player_id):
        player = self._player(player_id)
        if player["bonus"] is None:
            raise ValueError("Generate a bonus challenge first.")
        return self._solution(player["bonus"])

    @staticmethod
    def _solution(challenge):
        if not challenge["solved"]:
            raise ValueError("Solve the mission before viewing its solution trace.")
        result = run_cipher(
            challenge["cipher"],
            "decrypt",
            _ciphertext_text(challenge["ciphertext"]),
            challenge["decrypt_key_data"],
            enable_trace=True,
        )
        if not result["success"]:
            raise RuntimeError(result["error"])
        return {"output": result["output"], "trace": result["trace"]}

    def next(self, player_id):
        player = self._player(player_id)
        if player["completed"]:
            return self._public_state(player_id)
        if not player["challenge"]["solved"]:
            raise ValueError("Solve the current mission before continuing.")
        next_index = player["level_index"] + 1
        if next_index >= len(LEVELS):
            player["completed"] = True
            return self._public_state(player_id)
        player["level_index"] = next_index
        player["challenge"] = self._make_challenge(next_index)
        return self._public_state(player_id)

    def bonus(self, player_id):
        player = self._player(player_id)
        player["bonus"] = self._make_challenge(random.randrange(len(LEVELS)), bonus=True)
        return self._challenge_view(player["bonus"], player, bonus=True)

    def campaign(self, player_id):
        player = self._player(player_id)
        return self._public_state(player_id, campaign=True)

    def _player(self, player_id):
        self._validate_player_id(player_id)
        if player_id not in self._players:
            raise ValueError("Quest session not found. Start a quest first.")
        return self._players[player_id]

    def _make_challenge(self, level_index, bonus=False):
        level = LEVELS[level_index]
        variant = random.choice(level["variants"])
        key_data = dict(variant["key_data"])
        encrypt_result = run_cipher(
            level["cipher"], "encrypt", variant["plaintext"], key_data, enable_trace=False
        )
        if not encrypt_result["success"]:
            raise RuntimeError(encrypt_result["error"])

        if level["cipher"] == "rsa":
            keys = generate_rsa_keys(key_data["p"], key_data["q"], enable_trace=False)
            if not keys["success"]:
                raise RuntimeError(keys["error"])
            decrypt_key_data = {"private_key": keys["private_key"]}
        else:
            decrypt_key_data = key_data

        check = run_cipher(
            level["cipher"],
            "decrypt",
            _ciphertext_text(encrypt_result["output"]),
            decrypt_key_data,
            enable_trace=False,
        )
        if not check["success"]:
            raise RuntimeError(check["error"])
        pad_char = level.get("pad_char", "X")
        if _normalize_answer(check["output"], level["comparison"], pad_char) != _normalize_answer(
            variant["plaintext"], level["comparison"], pad_char
        ):
            raise RuntimeError(f"Generated {level['cipher']} challenge failed its round-trip check.")

        return {
            "id": str(uuid.uuid4()),
            "level_index": level_index,
            "cipher": level["cipher"],
            "title": level["title"],
            "briefing": (
                "A randomized intercept has been prepared from the lab's cipher library."
                if bonus
                else level["briefing"]
            ),
            "ciphertext": encrypt_result["output"],
            "plaintext": variant["plaintext"],
            "decrypt_key_data": decrypt_key_data,
            "key_clue": variant["key_clue"],
            "hints": variant["hints"],
            "hints_used": 0,
            "hint_penalty": 0,
            "solved": False,
            "comparison": level["comparison"],
            "pad_char": pad_char,
            "bonus": bonus,
        }

    def _public_state(self, player_id, campaign=False):
        player = self._player(player_id)
        challenge = player["challenge"] if campaign else (player["bonus"] or player["challenge"])
        return {
            "player_id": player_id,
            "level": min(player["level_index"] + 1, len(LEVELS)),
            "total_levels": len(LEVELS),
            "score": player["score"],
            "streak": player["streak"],
            "completed": player["completed"],
            "challenge": self._challenge_view(
                challenge, player, bonus=challenge["bonus"]
            ),
        }

    @staticmethod
    def _challenge_view(challenge, player, bonus=False):
        return {
            "id": challenge["id"],
            "level": challenge["level_index"] + 1,
            "total_levels": len(LEVELS),
            "title": "Bonus Intercept" if bonus else challenge["title"],
            "briefing": challenge["briefing"],
            "cipher_type": challenge["cipher"],
            "ciphertext": challenge["ciphertext"],
            "ciphertext_display": _ciphertext_text(challenge["ciphertext"]),
            "key_clue": challenge["key_clue"],
            "hints_remaining": len(challenge["hints"]) - challenge["hints_used"],
            "solved": challenge["solved"],
            "bonus": bonus,
            "score": player["score"],
            "streak": player["streak"],
        }
