"""Skip-or-pass live OpenAI-compat LlmPort (INIT-008 W5)."""

from __future__ import annotations

import os
from pathlib import Path

from intentifier.args.types import ArgsResult
from intentifier.classify import Prediction
from intentifier.config import Settings
from intentifier.llm import build_llm_port


def main() -> int:
    llm_port = os.environ.get("LLM_PORT", "").strip() or "fake"
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if llm_port != "openai_compat" or not api_key:
        print("SKIP verify_llm_openai_compat (LLM_PORT!=openai_compat or missing OPENAI_API_KEY)")
        return 0

    env_path = Path(".env")
    if not env_path.is_file():
        print("SKIP verify_llm_openai_compat (.env missing)")
        return 0

    settings = Settings.load(env_path)
    if settings.llm_port != "openai_compat" or not settings.openai_api_key:
        print("SKIP verify_llm_openai_compat (settings not openai_compat)")
        return 0

    port = build_llm_port(settings)
    prediction = Prediction(
        capability_id="knowledge",
        capability_distance=0.1,
        capability_top_k=[("knowledge", 0.1)],
        intent_id="live_data",
        distance=0.1,
        top_k=[("live_data", 0.1)],
        embed_ms=0.0,
        classify_ms=0.0,
        total_ms=0.0,
    )
    args = ArgsResult(
        intent_id="live_data",
        cara_action="knowledge.live_data",
        args={"query": "What is 2+2?"},
        missing_required=(),
        rule_strength=0.9,
    )
    text = port.phrase_knowledge("What is 2+2?", prediction, args)
    if not text.strip():
        print("FAIL verify_llm_openai_compat empty phrase")
        return 1
    print(f"PASS verify_llm_openai_compat phrase_len={len(text)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
