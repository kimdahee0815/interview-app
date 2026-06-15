from __future__ import annotations

import os
from typing import Any

import httpx
from dotenv import load_dotenv
import json

load_dotenv()


def get_backend_url() -> str:
    """면접 코치 FastAPI 백엔드 주소를 환경변수 또는 기본값으로 가져옵니다."""
    return os.getenv("BACKEND_URL", "http://localhost:8000")


def post_interview_message(message: str) -> dict[str, Any]:
    """면접 코치 백엔드에 일반 응답 요청을 보냅니다."""
    with httpx.Client(base_url=get_backend_url(), timeout=10.0) as client:
        response = client.post("/agents/stream", json={"message": message})
        response.raise_for_status()
        return response.json()
    
from collections.abc import Iterator

def stream_interview_message(message: str, mode: str = "single") -> Iterator[str]:
    """면접 코치 백엔드의 SSE 응답을 순서대로 전달합니다."""
    payload = {"message": message, "mode": mode}
    url = f"{get_backend_url()}/agents/stream"

    with httpx.stream("POST", url, json=payload, timeout=30.0) as response:
        response.raise_for_status()
        for line in response.iter_lines():
            if not line or not line.startswith("data:"):
                continue
            raw = line[5:].strip()
            if raw == "[DONE]":
                break
            yield json.loads(raw)

def render_streaming_answer(
    placeholder: Any,
    message: str,
    mode: str = "single",
    status_placeholder: Any | None = None,
) -> str:
    """스트리밍 토큰을 누적해 면접 코치 답변을 화면에 표시합니다."""
    full_text = ""

    for payload in stream_interview_message(message, mode):
        if payload["type"] == "token":
            full_text += payload["delta"]
            placeholder.markdown(full_text)
        elif payload["type"] == "status" and status_placeholder is not None:
            status_placeholder.caption(f"[{payload['label']}] {payload.get('detail', '')}")

    return full_text
