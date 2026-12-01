import argparse
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

import advanced
import basic
from tools import ADVANCED_GROSS, ADVANCED_NET, BASIC_EXPECTED, contains_number

ALIASES = ["openai-gpt-4o-mini", "gemini-flash"]
LOOPS = {"basic": basic.run, "advanced": advanced.run}


def require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Missing environment variable {name}. Set it in .env.")
    return value


def basic_ok(result: basic.LoopResult) -> str | None:
    if not any(item.get("result") == BASIC_EXPECTED for item in result.tool_results):
        return f"calculate did not return {BASIC_EXPECTED}"
    if not contains_number(result.answer, BASIC_EXPECTED):
        return f"answer is missing {BASIC_EXPECTED}"
    return None


def advanced_ok(result: basic.LoopResult) -> str | None:
    if result.iterations < 2:
        return "finished in one iteration"
    nets = [item.get("result") for item in result.tool_results]
    grosses = [item.get("gross") for item in result.tool_results]
    if ADVANCED_NET not in nets:
        return f"calculate did not return {ADVANCED_NET}"
    if ADVANCED_GROSS not in grosses:
        return f"add_vat did not return gross {int(ADVANCED_GROSS)}"
    if not contains_number(result.answer, ADVANCED_NET):
        return f"answer is missing {ADVANCED_NET}"
    if not contains_number(result.answer, ADVANCED_GROSS):
        return f"answer is missing {int(ADVANCED_GROSS)}"
    return None


CHECKS = {"basic": basic_ok, "advanced": advanced_ok}


def parse_args():
    parser = argparse.ArgumentParser(description="Run both tool loops against the LiteLLM proxy.")
    parser.add_argument("--alias", action="append", choices=ALIASES, help="Alias to call. Repeatable.")
    parser.add_argument("--loop", choices=sorted(LOOPS), help="Run one loop instead of both.")
    return parser.parse_args()


def main() -> int:
    load_dotenv()
    args = parse_args()
    aliases = args.alias or ALIASES
    loop_names = [args.loop] if args.loop else list(LOOPS)
    client = OpenAI(api_key=require_env("LITELLM_API_KEY"), base_url=require_env("LITELLM_BASE_URL"))

    failed = False
    for alias in aliases:
        for name in loop_names:
            print(f"--- {name} {alias} ---")
            try:
                result = LOOPS[name](client, alias)
            except Exception as exc:
                print(f"FAIL ({type(exc).__name__}: {exc})")
                failed = True
                continue
            print("--- Response text: ---")
            print(result.answer)
            reason = CHECKS[name](result)
            if reason:
                print(f"FAIL ({reason})")
                failed = True
            else:
                print("PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
