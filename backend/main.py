from pathlib import Path
import sys
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from logic.hangman import create_game_state, get_game_payload, make_guess


app = FastAPI(title='Hangman API')

# In-memory store for demo/class project usage.
GAMES = {}


class GuessRequest(BaseModel):
    gameId: str
    letter: str


@app.get('/api/health')
def health_check():
    return {'ok': True}


@app.post('/api/new-game')
def new_game():
    game_id = str(uuid4())
    state = create_game_state()
    GAMES[game_id] = state
    return {'gameId': game_id, 'state': get_game_payload(state, 'New game started.')}


@app.get('/api/game/{game_id}')
def get_game(game_id: str):
    state = GAMES.get(game_id)
    if state is None:
        raise HTTPException(status_code=404, detail='Game not found.')
    return {'gameId': game_id, 'state': get_game_payload(state)}


@app.post('/api/guess')
def guess_letter(payload: GuessRequest):
    state = GAMES.get(payload.gameId)
    if state is None:
        raise HTTPException(status_code=404, detail='Game not found.')

    next_state = make_guess(state, payload.letter)
    return {'gameId': payload.gameId, 'state': next_state}
