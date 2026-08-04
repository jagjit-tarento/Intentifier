"""Run registered verify scripts that exist. Skip missing future-wave modules."""

from __future__ import annotations

import importlib

# Only modules that have landed. Append as waves complete.
REGISTERED = (
    "tests.verify.verify_data_load_counts",
    "tests.verify.verify_precompute_hf_fixture",
    "tests.verify.verify_classify_fixture_intent",
    "tests.verify.verify_batch_benchmark_tsv",
    "tests.verify.verify_tui_app_boots",
    "tests.verify.verify_tui_type_classify",
    "tests.verify.verify_tui_select_random",
    "tests.verify.verify_tui_batch_summary",
    "tests.verify.verify_embedder_bakeoff",
    "tests.verify.verify_encoder_bakeoff_012",
    "tests.verify.verify_assistant_eval",
    "tests.verify.verify_assistant_eval_in",
    "tests.verify.verify_llm_openai_compat",
    "tests.verify.verify_extract_bakeoff",
    "tests.verify.verify_extract_baseline_in",
    "tests.verify.verify_extract_baseline_open_place",
    "tests.verify.verify_assistant_eval_open_place",
    "tests.verify.verify_dual_open_acceptance_012",
    "tests.verify.verify_full_bank_acceptance",
)


def main() -> int:
    results: list[tuple[str, str]] = []
    overall = 0

    for mod_name in REGISTERED:
        try:
            module = importlib.import_module(mod_name)
        except ModuleNotFoundError:
            results.append((mod_name, "SKIP (not present)"))
            continue

        code = int(module.main())
        status = "PASS" if code == 0 else f"FAIL ({code})"
        results.append((mod_name, status))
        if code != 0:
            overall = 1

    print("verify_all summary:")
    for name, status in results:
        print(f"  {status}: {name}")
    return overall


if __name__ == "__main__":
    raise SystemExit(main())
