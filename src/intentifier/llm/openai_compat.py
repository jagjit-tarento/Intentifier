"""OpenAI-compatible chat LlmPort (INIT-008 W5)."""

from __future__ import annotations

import json
import re
from typing import Any

import httpx

from intentifier.args.schema import load_arg_schemas
from intentifier.args.types import ArgsResult
from intentifier.classify import Prediction
from intentifier.llm.repair import apply_repair_fills
from intentifier.llm.types import RepairDecision
from intentifier.response import format_ask_message, format_phrase

_JSON_OBJECT = re.compile(r"\{[^{}]*\}", re.DOTALL)


class OpenAICompatLlmPort:
    """Chat Completions adapter: constrained repair + knowledge/tool phrase."""

    def __init__(
        self,
        *,
        model_id: str,
        api_key: str,
        base_url: str,
        client: httpx.Client | None = None,
        timeout: float = 60.0,
    ) -> None:
        if not api_key:
            raise ValueError("api_key is required for OpenAICompatLlmPort")
        self._model_id = model_id
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._client = client or httpx.Client(timeout=timeout)
        self._owns_client = client is None

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def repair_or_decide(
        self,
        text: str,
        prediction: Prediction,
        args_result: ArgsResult,
    ) -> RepairDecision:
        if not args_result.missing_required:
            return RepairDecision(args_result=args_result, ready=True, ask_message=None)
        try:
            fills = self._request_repair_json(text, prediction, args_result)
        except Exception:
            return RepairDecision(
                args_result=args_result,
                ready=False,
                ask_message=format_ask_message(args_result.missing_required),
            )
        return apply_repair_fills(args_result, fills, intent_id=prediction.intent_id)

    def phrase(self, cara_action: str, args: dict[str, str], tool_result: dict) -> str:
        try:
            content = self._chat(
                system="You briefly confirm a completed in-car assistant action for the driver.",
                user=(
                    f"cara_action={cara_action}\nargs={json.dumps(args, sort_keys=True)}\n"
                    f"tool_result={json.dumps(tool_result, sort_keys=True)}\n"
                    "Reply in one short sentence."
                ),
            )
            if content:
                return content
        except Exception:
            pass
        return format_phrase(cara_action, args, tool_result)

    def phrase_knowledge(
        self,
        text: str,
        prediction: Prediction,
        args_result: ArgsResult,
    ) -> str:
        query = args_result.args.get("query") or text.strip()
        try:
            content = self._chat(
                system=(
                    "You are an in-car assistant answering a factual or trivia question. "
                    "Be concise (1–3 sentences). Do not invent vehicle tool calls."
                ),
                user=f"intent={prediction.intent_id}\nquery={query}\nutterance={text}",
            )
            if content:
                return content
        except Exception:
            pass
        return f"Knowledge ({prediction.intent_id}): {query}"

    def _request_repair_json(
        self,
        text: str,
        prediction: Prediction,
        args_result: ArgsResult,
    ) -> dict[str, str]:
        schema = load_arg_schemas().for_intent(prediction.intent_id)
        missing = list(args_result.missing_required)
        arg_hints = {
            name: {"type": schema.args[name].type, "required": schema.args[name].required}
            for name in missing
            if name in schema.args
        }
        raw = self._chat(
            system=(
                "Return ONLY a JSON object whose keys are a subset of the missing arg names. "
                "String values only. No markdown."
            ),
            user=(
                f"utterance={text}\nintent={prediction.intent_id}\n"
                f"current_args={json.dumps(args_result.args, sort_keys=True)}\n"
                f"missing_required={json.dumps(missing)}\n"
                f"arg_hints={json.dumps(arg_hints)}\n"
            ),
        )
        return _parse_json_object(raw)

    def _chat(self, *, system: str, user: str) -> str:
        response = self._client.post(
            f"{self._base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self._api_key}"},
            json={
                "model": self._model_id,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                "temperature": 0,
            },
        )
        response.raise_for_status()
        payload: dict[str, Any] = response.json()
        choices = payload.get("choices") or []
        if not choices:
            return ""
        message = choices[0].get("message") or {}
        content = message.get("content") or ""
        return str(content).strip()


def _parse_json_object(raw: str) -> dict[str, str]:
    text = raw.strip()
    if not text:
        return {}
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        match = _JSON_OBJECT.search(text)
        if not match:
            return {}
        try:
            data = json.loads(match.group(0))
        except json.JSONDecodeError:
            return {}
    if not isinstance(data, dict):
        return {}
    out: dict[str, str] = {}
    for key, value in data.items():
        if value is None:
            continue
        s = str(value).strip()
        if s:
            out[str(key)] = s
    return out
