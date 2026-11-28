"""Thin client for the Wispr Flow Voice API (REST). The key stays on the server."""
import os

import httpx

URL = "https://platform-api.wisprflow.ai/api/v1/dash/api"


class KeyNotSet(Exception):
    pass


class Unreachable(Exception):
    """No internet, DNS failure or timeout: the browser keeps the audio and retries later."""


def api_key():
    """The Wispr Flow key, or '' when unset or still the .env.example placeholder."""
    key = os.getenv("WISPR_API_KEY", "").strip()
    return "" if key.lower().startswith("your") else key


async def transcribe(audio_b64, languages, dictionary):
    """audio_b64: base64 of a 16 kHz mono WAV. dictionary: shop names to bias spelling."""
    key = api_key()
    if not key:
        raise KeyNotSet()
    payload = {"audio": audio_b64, "language": languages,
               "context": {"dictionary_context": dictionary[:100], "app": {"type": "other"}}}
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(URL, json=payload, headers={"Authorization": f"Bearer {key}"})
    except (httpx.ConnectError, httpx.TimeoutException) as err:
        raise Unreachable(str(err)) from err
    resp.raise_for_status()
    return resp.json()  # {"text": ..., "detected_language": ..., ...}
