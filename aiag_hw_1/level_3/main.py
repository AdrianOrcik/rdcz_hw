import argparse
import sys

from dotenv import load_dotenv

import providers.anthropic_provider as anthropic_provider
import providers.cerebras_provider as cerebras_provider
import providers.cursor_provider as cursor_provider
import providers.gemini_provider as gemini_provider
import providers.grok_provider as grok_provider
import providers.huggingface_provider as huggingface_provider
import providers.openai_provider as openai_provider
import providers.openrouter_provider as openrouter_provider
import providers.unsloth_provider as unsloth_provider
from calculator import EXPECTED, QUESTION

PROVIDERS = [
    openai_provider,
    anthropic_provider,
    gemini_provider,
    grok_provider,
    openrouter_provider,
    huggingface_provider,
    cerebras_provider,
    unsloth_provider,
    cursor_provider,
]


def answer_has_expected(answer: str) -> bool:
    normalized = answer.replace(",", "").replace(" ", "").replace("_", "")
    return str(EXPECTED) in normalized


def tool_hit_expected(tool_results: list[dict]) -> bool:
    return any(item.get("result") == EXPECTED for item in tool_results)


def select(names: list[str] | None):
    by_name = {provider.NAME: provider for provider in PROVIDERS}
    if not names:
        return PROVIDERS
    unknown = [name for name in names if name not in by_name]
    if unknown:
        valid = ", ".join(provider.NAME for provider in PROVIDERS)
        print(
            f"Unknown provider: {', '.join(unknown)}. Valid: {valid}",
            file=sys.stderr,
        )
        raise SystemExit(2)
    return [by_name[name] for name in names]


def list_providers(chosen) -> None:
    for provider in chosen:
        missing = provider.missing_env()
        if missing:
            print(f"{provider.NAME:<12} missing: {', '.join(missing)}")
        else:
            print(f"{provider.NAME:<12} configured")


def check_providers(chosen, selected_explicitly: bool) -> int:
    failed = False
    for provider in chosen:
        print(f"--- {provider.NAME} ---")
        missing = provider.missing_env()
        if missing:
            status = "FAIL" if selected_explicitly else "SKIP"
            print(f"{status} (missing: {', '.join(missing)})")
            failed = failed or selected_explicitly
            continue
        try:
            result = provider.run(QUESTION)
        except Exception as exc:
            print(f"FAIL ({type(exc).__name__}: {exc})")
            failed = True
            continue
        if not tool_hit_expected(result.tool_results):
            print(f"FAIL (calculate did not return {EXPECTED})")
            failed = True
            continue
        if not answer_has_expected(result.answer):
            print(f"FAIL (answer does not contain {EXPECTED})")
            print(result.answer)
            failed = True
            continue
        print("PASS")
        print("--- Response text: ---")
        print(result.answer)
    return 1 if failed else 0


def main() -> int:
    load_dotenv()
    parser = argparse.ArgumentParser(description="Run the Level 3 calculate scenario per provider.")
    parser.add_argument(
        "--list",
        action="store_true",
        help="Show which providers have their env vars set. Does not call any API.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Run the scenario for every configured provider. This is the default.",
    )
    parser.add_argument(
        "--only",
        nargs="+",
        metavar="PROVIDER",
        help="Limit --list or the run to these providers.",
    )
    args = parser.parse_args()
    chosen = select(args.only)
    if args.list:
        list_providers(chosen)
        return 0
    return check_providers(chosen, selected_explicitly=bool(args.only))


if __name__ == "__main__":
    raise SystemExit(main())
