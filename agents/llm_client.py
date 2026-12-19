"""Central Groq adapter with bounded retry and explicit failure classification."""
from __future__ import annotations
import os
import time
from dataclasses import dataclass
from typing import Optional

@dataclass
class LLMResult:
    text: Optional[str]
    mode: str
    reason: str = ""

def _secret(name: str, default: str = "") -> str:
    try:
        import streamlit as st
        value = st.secrets.get(name, default)
        if value:
            return str(value).strip()
    except Exception:
        pass
    return os.getenv(name, default).strip()

def generate_text(system_prompt: str, user_prompt: str, max_tokens: int = 1800) -> LLMResult:
    api_key = _secret("GROQ_API_KEY")
    model = _secret("GROQ_MODEL", "openai/gpt-oss-120b")
    if not api_key:
        return LLMResult(None, "demo", "No GROQ_API_KEY configured")
    try:
        from groq import Groq
        client = Groq(api_key=api_key, timeout=35.0, max_retries=0)
        last_error = None
        for attempt in range(2):
            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0.2,
                    max_tokens=max_tokens,
                )
                content = response.choices[0].message.content or ""
                if not content.strip():
                    return LLMResult(None, "demo", "The model returned an empty response")
                return LLMResult(content.strip(), "live")
            except Exception as exc:
                last_error = exc
                status = getattr(exc, "status_code", None)
                # Do not retry authentication, model, permission, or quota errors.
                if status in (400, 401, 403, 404, 413, 429):
                    break
                if attempt == 0:
                    time.sleep(1.0)
        status = getattr(last_error, "status_code", None)
        if status == 401:
            reason = "Groq rejected the API key (401). Check or rotate the key in Streamlit Secrets."
        elif status == 403:
            reason = "Groq denied access (403). Check model and account permissions."
        elif status == 404:
            reason = "The configured Groq model was not found (404). Check GROQ_MODEL."
        elif status == 429:
            reason = "Groq rate limit or quota reached (429). Demo mode is active for this run."
        elif status == 413:
            reason = "The request was too large (413). Reduce the supplied context."
        elif status == 400:
            reason = "Groq rejected the request (400). Check model parameters and request format."
        else:
            reason = f"Groq request failed ({type(last_error).__name__}). Demo mode is active."
        return LLMResult(None, "demo", reason)
    except ImportError:
        return LLMResult(None, "demo", "Groq SDK is not installed")
    except Exception as exc:
        return LLMResult(None, "demo", f"AI service unavailable ({type(exc).__name__})")
