# AIAG homework 1

Python skript zavolá LLM, model použije lokálny tool a výsledok sa vráti modelu. Kľúče sú len v prostredí, nikdy v kóde ani v gite. Každý level je vlastný `uv` projekt na Python 3.12. Zadanie je v [assignment.md](assignment.md).

Spoločný test je `7821 * 1287 = 10065627`. Číslo je zámerne veľké, aby ho model nerátal z pamäte. Level 2 a advanced časť levelu 4 pridávajú druhý krok: `1200 * 35 = 42000`, potom 20 % DPH, `gross = 50400`.

## Level 1 — OpenAI, jeden tool

[level_1/main.py](level_1/main.py) volá OpenAI Chat Completions cez SDK `openai`. Model je `gpt-4o-mini` z `OPENAI_MODEL`. Jediný tool je `calculate` (sčítanie, odčítanie, násobenie, delenie). Skript spraví dva cally: prvý nechá model zavolať tool, druhý mu vráti výsledok a vytlačí finálnu vetu.

```bash
cd level_1
cp .env.example .env   # OPENAI_API_KEY, OPENAI_MODEL
uv sync
uv run main.py
```

Úspech: vo vete na `What is 7821 multiplied by 1287?` je `10065627`. Detail: [level_1/README.md](level_1/README.md).

## Level 2 — OpenAI, slučka a dva tooly

[level_2/main.py](level_2/main.py) používa ten istý klient a kľúč. Slučka volá model znova, kým odpoveď nemá tool call, najviac 5-krát. V jednej odpovedi spracuje všetky tool cally. Druhý tool je lokálne `add_vat`, bez ďalšieho API.

```bash
cd level_2
cp .env.example .env
uv sync
uv run main.py
```

Úspech: log má viac ako jednu iteráciu a finálna veta na `Calculate 1200 multiplied by 35, then add 20% VAT to that result.` obsahuje `42000` aj `50400`. Detail: [level_2/README.md](level_2/README.md).

## Level 3 — iný provider, jeden beh

Ten istý basic scenár ako level 1, ale každý provider má vlastný skript v [level_3/providers/](level_3/providers). Do OpenAI skriptu z levelu 1 sa to nemieša. Runner je [level_3/main.py](level_3/main.py).

Natívne SDK:

| Provider | Skript | Balík |
| --- | --- | --- |
| OpenAI | `providers/openai_provider.py` | `openai` |
| Anthropic Messages | `providers/anthropic_provider.py` | `anthropic` |
| Google Gemini | `providers/gemini_provider.py` | `google-genai` |
| Cursor agent | `providers/cursor_provider.py` | `cursor-sdk` |

Cursor v zadaní nie je. Je to naviac, lokálny agent cez `cursor-sdk`.

OpenAI SDK s iným `base_url`:

| Provider | Skript | Auth |
| --- | --- | --- |
| xAI Grok | `providers/grok_provider.py` | `GROK_API_KEY` alebo `XAI_API_KEY` |
| OpenRouter | `providers/openrouter_provider.py` | `OPENROUTER_API_KEY` |
| Hugging Face router | `providers/huggingface_provider.py` | `HF_TOKEN` |
| Cerebras | `providers/cerebras_provider.py` | `CEREBRAS_API_KEY` |
| Unsloth Studio | `providers/unsloth_provider.py` | `UNSLOTH_API_KEY`, lokálne `http://localhost:8888/v1` |

```bash
cd level_3
cp .env.example .env
uv sync
uv run main.py --list
uv run main.py --check
uv run main.py --only anthropic gemini
```

`PASS` znamená, že `calculate` vrátil `10065627` a číslo je v odpovedi. Prázdny kľúč je pri `--check` `SKIP`, pri `--only` `FAIL`. Exit code `1` je, keď vybraný provider zlyhá. Presné príkazy: [level_3/README.md](level_3/README.md) a [level_3/help.md](level_3/help.md).

## Level 4 — LiteLLM proxy

[level_4/main.py](level_4/main.py) používa jeden OpenAI klient proti `http://localhost:4000`. Formát ostáva Chat Completions. Provider sa nemení prepisom klienta, ale aliasom v poli `model`: `openai-gpt-4o-mini` a `gemini-flash`. Oba loopy zdieľajú [level_4/tools.py](level_4/tools.py). Kľúče providerov sú na proxy, v tomto scripte je len `LITELLM_API_KEY` a `LITELLM_BASE_URL`.

Proxy nie je v tomto repe. Treba ju mať spustenú skôr (lokálny stack z lekcie `11_litellm`). Aliasy na nej smerujú na `openai/gpt-4o-mini` a `gemini/gemini-3.5-flash-lite`.

```bash
cd level_4
cp .env.example .env   # LITELLM_API_KEY = kľúč proxy
uv sync
uv run main.py
uv run main.py --alias gemini-flash --loop basic
uv run main.py --alias openai-gpt-4o-mini --loop advanced
```

Default pustí basic aj advanced proti obom aliasom a sám vypíše `PASS` alebo `FAIL`. Basic musí obsahovať `10065627`. Advanced musí mať aspoň dve iterácie a vo vete `42000` aj `50400`. Detail: [level_4/README.md](level_4/README.md).

## Čo bolo reálne pustené

Napojený provider nie je to isté ako overený beh.

- Level 4 prešiel všetky štyri kombinácie: `basic` aj `advanced` na `openai-gpt-4o-mini` a `gemini-flash`.
- Level 3 s kľúčom a `PASS`: OpenAI `gpt-4o-mini`, Anthropic, Gemini, Cursor. V lokálnom `.env` (nie je v gite) sú teraz `claude-haiku-5-5`, `gemini-3.1-flash-lite` a Cursor model `grok-4.7`.
- Zadanie uvádza `claude-sonnet-4-5` a `gemini-2.5-flash`. Tie idy na nových kľúčoch nejdú: Claude 4.5 je retired, Gemini 2.5 je pre nové kľúče zatvorený. Preto beh použil náhrady vyššie. V `.env.example` ostávajú názvy zo zadania.
- Level 3 len napojené, v tomto behu bez kľúča: Grok, OpenRouter, Hugging Face, Cerebras, Unsloth. Zadanie ich nevyžaduje všetky naraz.
