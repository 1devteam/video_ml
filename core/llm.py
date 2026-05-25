from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class LLMRequest:
    system_prompt: str
    user_prompt: str
    response_format: str = "text"
    temperature: float = 0.2


@dataclass(frozen=True)
class LLMResponse:
    provider: str
    model: str
    content: str
    request_fingerprint: str


class LLMAdapter(Protocol):
    provider: str
    model: str

    def generate(self, request: LLMRequest) -> LLMResponse:
        ...


class MockLLMAdapter:
    provider = "mock"
    model = "offline-deterministic-v1"

    def generate(self, request: LLMRequest) -> LLMResponse:
        fingerprint = fingerprint_request(request)
        content = (
            f"[mock:{fingerprint[:12]}] "
            f"System={request.system_prompt[:80]!r}; "
            f"User={request.user_prompt[:160]!r}; "
            f"Format={request.response_format}"
        )

        return LLMResponse(
            provider=self.provider,
            model=self.model,
            content=content,
            request_fingerprint=fingerprint,
        )


def fingerprint_request(request: LLMRequest) -> str:
    payload = "\n".join(
        [
            request.system_prompt,
            request.user_prompt,
            request.response_format,
            str(request.temperature),
        ]
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
