import json
import os
import urllib.request
from typing import Any
from dotenv import load_dotenv
from pydantic import BaseModel, create_model

load_dotenv()
ANKI_CONNECT_PORT = os.getenv("ANKI_CONNECT_PORT", "8765")
ANKI_CONNECT_URL = f"http://127.0.0.1:{ANKI_CONNECT_PORT}"

def _anki_connect_request(action: str, **params: Any) -> dict:
    return {"action": action, "params": params, "version": 6}

def _anki_connect_invoke(action: str, **params: Any) -> Any:
    request_json = json.dumps(_anki_connect_request(action, **params)).encode("utf-8")
    response = json.load(
        urllib.request.urlopen(urllib.request.Request(ANKI_CONNECT_URL, request_json))
    )

    if len(response) != 2:
        raise Exception("response has an unexpected number of fields")
    if "error" not in response:
        raise Exception("response is missing required error field")
    if "result" not in response:
        raise Exception("response is missing required result field")
    if response["error"] is not None:
        raise Exception(response["error"])

    return response["result"]

def _fetch_note_types() -> list[str]:
    return _anki_connect_invoke("modelNames")

def _fetch_note_type_fields(note_type_name: str) -> list[str]:
    model_info = _anki_connect_invoke("modelFieldNames", modelName=note_type_name)
    return model_info



def _fetch_deck_names() -> list[str]:
    return _anki_connect_invoke("deckNames")
