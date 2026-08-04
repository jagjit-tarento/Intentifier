"""OpenAI-compatible chat LlmPort (INIT-008 W5; INIT-012 structured repair)."""

from __future__ import annotations

import json
import re
from typing import Any

import httpx

from intentifier.args.schema import load_arg_schemas
from intentifier.args.types import ArgsResult
from intentifier.classify import Prediction
from intentifier.llm.repair import validate_structured_repair
from intentifier.llm.types import RepairDecision
from intentifier.response import format_ask_message, format_phrase

_JSON_OBJECT = re.compile(r"\{.*\}", re.DOTALL)


class OpenAICompatLlmPort:
    """Chat Completions adapter: structured `{intent, args}` repair + phrase."""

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
        try:
            payload = self._request_structured_json(text, prediction, args_result)
        except Exception:
            return RepairDecision(
                args_result=args_result,
                ready=False,
                ask_message=format_ask_message(
                    args_result.missing_required or ("intent",),
                    args_result.place_candidates,
                ),
            )
        intent = str(payload.get("intent") or prediction.intent_id).strip()
        raw_args = payload.get("args")
        if isinstance(raw_args, dict):
            args = {str(k): str(v) for k, v in raw_args.items() if str(v).strip()}
        else:
            # Backward-compat: flat missing-key object without wrapper.
            args = {str(k): str(v) for k, v in payload.items() if k != "intent" and str(v).strip()}
            if not intent:
                intent = prediction.intent_id
            if not args and args_result.args:
                args = dict(args_result.args)
        if not intent:
            return RepairDecision(
                args_result=args_result,
                ready=False,
                ask_message=format_ask_message(("intent",)),
            )
        return validate_structured_repair(intent_id=intent, args=args)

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

    def _request_structured_json(
        self,
        text: str,
        prediction: Prediction,
        args_result: ArgsResult,
    ) -> dict[str, Any]:
        try:
            schema = load_arg_schemas().for_intent(prediction.intent_id)
            arg_hints = {
                name: {"type": arg.type, "required": arg.required}
                for name, arg in schema.args.items()
            }
        except Exception:
            arg_hints = {}
        raw = self._chat(
            system=(
                "Return ONLY a JSON object with keys intent (string leaf id) and args "
                "(object of string values). No markdown."
            ),
            user=(
                f"utterance={text}\npredicted_intent={prediction.intent_id}\n"
                f"current_args={json.dumps(args_result.args, sort_keys=True)}\n"
                f"missing_required={json.dumps(list(args_result.missing_required))}\n"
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


def _parse_json_object(raw: str) -> dict[str, Any]:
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
    return data
