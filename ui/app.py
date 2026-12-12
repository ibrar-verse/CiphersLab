from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from starlette.requests import Request

from engine.cipher_engine import generate_rsa_keys, run_cipher
from game.quest_manager import QuestManager


UI_DIR = Path(__file__).resolve().parent
app = FastAPI(title="CipherQuest Lab", version="1.0.0")
app.mount("/static", StaticFiles(directory=UI_DIR / "static"), name="static")
templates = Jinja2Templates(directory=UI_DIR / "templates")
quest_manager = QuestManager()


class CipherRequest(BaseModel):
    cipher: str
    mode: str
    text: str
    key_data: Any = Field(default_factory=dict)
    enable_trace: bool = True


class KeyGenerationRequest(BaseModel):
    p: Any
    q: Any


class PlayerRequest(BaseModel):
    player_id: str


class AnswerRequest(PlayerRequest):
    answer: str


class HintRequest(PlayerRequest):
    tier: int | None = None


class RestoreRequest(PlayerRequest):
    progress: dict[str, Any]


class StageRequest(PlayerRequest):
    stage: int


def _quest_call(function, *args):
    try:
        return function(*args)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(request, "index.html")


@app.get("/api/health")
def health():
    return {"success": True, "service": "CipherQuest Lab"}


@app.post("/api/cipher")
def cipher(request: CipherRequest):
    return run_cipher(
        request.cipher,
        request.mode,
        request.text,
        request.key_data,
        enable_trace=request.enable_trace,
    )


@app.post("/api/keys/rsa")
def rsa_keys(request: KeyGenerationRequest):
    return generate_rsa_keys(request.p, request.q)


@app.get("/api/quest/start")
def quest_start(player_id: str = Query(...)):
    return _quest_call(quest_manager.start, player_id)


@app.post("/api/quest/reset")
def quest_reset(request: PlayerRequest):
    return _quest_call(quest_manager.reset, request.player_id)


@app.post("/api/quest/restore")
def quest_restore(request: RestoreRequest):
    return _quest_call(quest_manager.restore, request.player_id, request.progress)


@app.post("/api/quest/hint")
def quest_hint(request: HintRequest):
    return _quest_call(quest_manager.hint, request.player_id, request.tier)


@app.post("/api/quest/verify")
def quest_verify(request: AnswerRequest):
    return _quest_call(quest_manager.verify, request.player_id, request.answer)


@app.get("/api/quest/solution")
def quest_solution(player_id: str = Query(...)):
    return _quest_call(quest_manager.solution, player_id)


@app.get("/api/quest/bonus/solution")
def quest_bonus_solution(player_id: str = Query(...)):
    return _quest_call(quest_manager.solution_bonus, player_id)


@app.get("/api/quest/campaign")
def quest_campaign(player_id: str = Query(...)):
    return _quest_call(quest_manager.campaign, player_id)


@app.post("/api/quest/next")
def quest_next(request: PlayerRequest):
    return _quest_call(quest_manager.next, request.player_id)


@app.post("/api/quest/stage")
def quest_stage(request: StageRequest):
    return _quest_call(quest_manager.select_stage, request.player_id, request.stage)


@app.post("/api/quest/bonus")
def quest_bonus(request: PlayerRequest):
    return _quest_call(quest_manager.bonus, request.player_id)


@app.post("/api/quest/bonus/hint")
def quest_bonus_hint(request: HintRequest):
    return _quest_call(quest_manager.hint_bonus, request.player_id, request.tier)


@app.post("/api/quest/bonus/verify")
def quest_bonus_verify(request: AnswerRequest):
    return _quest_call(
        quest_manager.verify_bonus, request.player_id, request.answer
    )
