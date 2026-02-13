#!/usr/bin/env python3
"""
Yandex Alice → OpenClaw Connector
Sends commands to Claw via Telegram, responds there.
"""
import json
import logging
import os
from typing import Optional

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("alice-connector")

app = FastAPI(title="Alice-Claw Connector")

# Telegram Bridge config
TG_BRIDGE_URL = os.environ.get("TG_BRIDGE_URL", "http://10.0.7.1:18800")
TG_BRIDGE_TOKEN = os.environ.get("TG_BRIDGE_TOKEN", "X_K6rjUFN1YGNUHXWxRWlA1iCNwrD1sGoYD_OMQNMKM")

# Workspace group with Alice topic (where Claw monitors)
WORKSPACE_CHAT_ID = -1003728274124
ALICE_TOPIC_ID = 472


async def send_to_claw(message: str) -> bool:
    """Send command to Claw via Telegram workspace."""
    headers = {"Authorization": f"Bearer {TG_BRIDGE_TOKEN}", "Content-Type": "application/json"}
    
    async with httpx.AsyncClient(timeout=3.0) as client:
        try:
            resp = await client.post(
                f"{TG_BRIDGE_URL}/send",
                headers=headers,
                json={
                    "chat_id": WORKSPACE_CHAT_ID,
                    "reply_to": ALICE_TOPIC_ID,
                    "text": f"🎙️ {message}"
                }
            )
            logger.info(f"Sent to workspace: {resp.status_code}")
            return resp.status_code == 200
        except Exception as e:
            logger.error(f"Send error: {e}")
            return False


def make_response(text: str, tts: Optional[str] = None, end_session: bool = False) -> dict:
    return {
        "response": {
            "text": text[:1024],
            "tts": (tts or text)[:1024],
            "end_session": end_session
        },
        "version": "1.0"
    }


@app.post("/alice")
async def alice_webhook(request: Request):
    try:
        body = await request.json()
        
        session = body.get("session", {})
        is_new = session.get("new", False)
        
        req = body.get("request", {})
        req_type = req.get("type", "")
        command = req.get("command", "") or req.get("original_utterance", "")
        
        if req_type == "ping":
            return JSONResponse(make_response("Понг!", end_session=True))
        
        if is_new and not command:
            return JSONResponse(make_response(
                "Привет! Я передаю команды Claw. Говори что нужно сделать."
            ))
        
        if command.lower() in ["выход", "выйти", "хватит", "пока", "стоп"]:
            return JSONResponse(make_response("Пока!", end_session=True))
        
        if not command.strip():
            return JSONResponse(make_response("Не расслышала."))
        
        # Send to Claw via Telegram
        logger.info(f"Command: {command}")
        success = await send_to_claw(command)
        
        if success:
            return JSONResponse(make_response(
                "Передала Claw. Ответ придёт в Телеграм.",
                "Передала. Ответ в Телеграме."
            ))
        else:
            return JSONResponse(make_response("Не удалось отправить команду."))
        
    except Exception as e:
        logger.exception(f"Error: {e}")
        return JSONResponse(make_response("Ошибка."))


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/")
async def root():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8095)
