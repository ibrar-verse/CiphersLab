import random
import re
import uuid

from engine.cipher_engine import generate_rsa_keys, run_cipher
from game.levels import LEVELS

HINT_PENALTIES = (5, 10, 15)
BASE_POINTS = 100


def _ciphertext_text(ciphertext):
    if isinstance(ciphertext, list):
        return " ".join(str(block) for block in ciphertext)
    return ciphertext


def _normalize_answer(answer, comparison):
    value = answer.strip()
    if comparison == "letters":
        return "".join(char for char in value.upper() if char.isalnum()).replace("J", "I")
    return re.sub(r"\s+", " ", value).casefold()


class QuestManager:
    def __init__(self):
        self._players = {}

    def start(self, player_id):
        self._validate_player_id(player_id)
        if player_id not in self._players:
            self._players[player_id] = self._new_player()
        return self._public_state(player_id)

    def reset(self, player_id):
        self._validate_player_id(player_id)
        self._players[player_id] = self._new_player()
        return self._public_state(player_id)

    @staticmethod
    def _new_player():
        return {
            "level_index": 0,
            "score": 0,
            "streak": 0,
            "challenge": None,
            "challenges": {},
            "completed": False,
            "bonus": None,
        }

    def restore(self, player_id, progress):
        self._validate_player_id(player_id)
        if not isinstance(progress, dict):
            raise ValueError("Quest progress must be an object.")
        level = self._bounded_int(progress.get("level", 1), "level", 1, len(LEVELS))
        score = self._bounded_int(progress.get("score", 0), "score", 0, 10000000)
        streak = self._bounded_int(progress.get("streak", 0), "streak", 0, len(LEVELS))
        completed = progress.get("completed", False)
        solved = progress.get("solved", False)
        if not isinstance(completed, bool) or not isinstance(solved, bool):
            raise ValueError("Quest completion values must be boolean.")

        player = self._new_player()
        player["level_index"] = level - 1
        player["score"] = score
        player["streak"] = streak
        player["completed"] = completed and level == len(LEVELS)
        player["challenge"] = self._make_challenge(level - 1)
        player["challenge"]["solved"] = (solved or player["completed"])
        self._players[player_id] = player
        return self._public_state(player_id)

    @staticmethod
    def _bounded_int(value, name, minimum, maximum):
        if isinstance(value, bool):
            raise ValueError(f"{name} must be an integer.")
        try:
            number = int(value)
        except (TypeError, ValueError):
            raise ValueError(f"{name} must be an integer.") from None
        if str(number) != str(value).strip() and not isinstance(value, int):
            raise ValueError(f"{name} must be an integer.")
        if not minimum <= number <= maximum:
            raise ValueError(f"{name} must be between {minimum} and {maximum}.")
        return number

    @staticmethod
    def _validate_player_id(player_id):
        if not isinstance(player_id, str) or not player_id.strip() or len(player_id) > 100:
            raise ValueError("A valid player_id is required.")

    def hint(self, player_id, tier=None):
        player = self._player(player_id)
        return self._request_hint(player, player["challenge"], tier)

    def hint_bonus(self, player_id, tier=None):
        player = self._player(player_id)
        if player["bonus"] is None:
            raise ValueError("Generate a bonus challenge first.")
        return self._request_hint(player, player["bonus"], tier)

    @staticmethod
    def _request_hint(player, challenge, tier):
        if challenge["solved"]:
            raise ValueError("This mission is already solved.")
        hint_index = challenge["hints_used"]
        if tier is not None and tier != hint_index + 1:
            raise ValueError("Hints must be requested in order, one tier at a time.")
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

        expected = _normalize_answer(challenge["plaintext"], challenge["comparison"])
        submitted = _normalize_answer(answer, challenge["comparison"])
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
        points = max(0, BASE_POINTS + min(player["streak"] * 10, 50)
                     + (25 if challenge["hints_used"] == 0 else 0)
                     - challenge["hint_penalty"])
        player["score"] += points
        player["streak"] += 1
        player["challenges"][challenge["level_index"]] = challenge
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

    def select_stage(self, player_id, stage):
        player = self._player(player_id)
        stage_index = self._bounded_int(stage, "stage", 1, len(LEVELS)) - 1
        if stage_index > player["level_index"]:
            raise ValueError("Complete the earlier missions before selecting this stage.")
        if stage_index == player["level_index"]:
            challenge = player["challenge"]
        else:
            challenge = player["challenges"].get(stage_index)
        if challenge is None:
            raise ValueError("This mission is not available yet.")
        player["challenge"] = challenge
        player["bonus"] = None
        return self._public_state(player_id)

    def next(self, player_id):
        player = self._player(player_id)
        if player["completed"]:
            return self._public_state(player_id)
        if player["challenge"]["level_index"] != player["level_index"]:
            raise ValueError("Return to your current mission before continuing.")
        if not player["challenge"]["solved"]:
            raise ValueError("Solve the current mission before continuing.")
        next_index = player["level_index"] + 1
        if next_index >= len(LEVELS):
            player["completed"] = True
            return self._public_state(player_id)
        player["level_index"] = next_index
        player["challenge"] = self._make_challenge(next_index)
        player["bonus"] = None
        return self._public_state(player_id)

    def bonus(self, player_id):
        player = self._player(player_id)
        player["bonus"] = self._make_challenge(random.randrange(len(LEVELS)), bonus=True)
        return self._challenge_view(player["bonus"], player, bonus=True)

    def campaign(self, player_id):
        player = self._player(player_id)
        if player["challenge"] is None:
            player["challenge"] = self._make_challenge(player["level_index"])
        return self._public_state(player_id, campaign=True)

    def _player(self, player_id):
        self._validate_player_id(player_id)
        if player_id not in self._players:
            raise ValueError("Quest session not found. Start a quest first.")
        player = self._players[player_id]
        if player["challenge"] is None:
            player["challenge"] = self._make_challenge(player["level_index"])
        return player

    def _make_challenge(self, level_index, bonus=False):
        level = LEVELS[level_index]
        variant = random.choice(level["variants"])
        plaintext = variant["plaintext"]
        if bonus:
            suffix = "".join(random.choice("ABCDEFGHJKLMNPQRSTUVWXYZ") for _ in range(5))
            plaintext = f"{plaintext} {suffix}"
        key_data = dict(variant["key_data"])
        encrypt_result = run_cipher(
            level["cipher"], "encrypt", plaintext, key_data, enable_trace=False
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

        ciphertext = encrypt_result["output"]
        check = run_cipher(
            level["cipher"],
            "decrypt",
            _ciphertext_text(ciphertext),
            decrypt_key_data,
            enable_trace=False,
        )
        if not check["success"]:
            raise RuntimeError(check["error"])
        if _normalize_answer(check["output"], level["comparison"]) != _normalize_answer(
            plaintext, level["comparison"]
        ):
            raise RuntimeError(f"Generated {level['cipher']} challenge failed its round-trip check.")

        return {
            "id": str(uuid.uuid4()),
            "level_index": level_index,
            "cipher": level["cipher"],
            "title": level["title"],
            "briefing": (
                "A fresh randomized intercept is ready for analysis."
                if bonus else level["briefing"]
            ),
            "ciphertext": ciphertext,
            "plaintext": plaintext,
            "decrypt_key_data": decrypt_key_data,
            "key_clue": variant["key_clue"],
            "hints": variant["hints"],
            "hints_used": 0,
            "hint_penalty": 0,
            "solved": False,
            "comparison": level["comparison"],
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
            "challenge": self._challenge_view(challenge, player, bonus=challenge["bonus"]),
        }

    @staticmethod
    def _challenge_view(challenge, player, bonus=False):
        return {
            "id": challenge["id"],
            "level": challenge["level_index"] + 1,
            "total_levels": len(LEVELS),
            "title": "Endless Challenge" if bonus else challenge["title"],
            "briefing": challenge["briefing"],
            "cipher_type": challenge["cipher"],
            "ciphertext": challenge["ciphertext"],
            "ciphertext_display": _ciphertext_text(challenge["ciphertext"]),
            "key_clue": challenge["key_clue"],
            "hints_remaining": len(challenge["hints"]) - challenge["hints_used"],
            "hints_used": challenge["hints_used"],
            "used_hints": challenge["hints"][:challenge["hints_used"]],
            "solved": challenge["solved"],
            "bonus": bonus,
            "score": player["score"],
            "streak": player["streak"],
            "completed": player["completed"],
        }
