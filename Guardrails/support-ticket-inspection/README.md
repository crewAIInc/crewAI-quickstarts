# Route support tickets when an inspection is unavailable

This [CrewAI Flow](https://docs.crewai.com/en/concepts/flows) records a route and reason for each synthetic support ticket. The inspection step calls [Little Canary’s offline replay](https://github.com/hermes-labs-ai/little-canary/blob/v0.5.2/docs/examples/01-recorded-canary-compromise.md), which verifies the bundled recording and re-runs the released behavioral analyzer on the recorded outputs. The Flow router sends a pass to a mock writer, a block to human review, and an unavailable inspection to hold.

## Run

From this directory with Python 3.12 and [uv](https://docs.astral.sh/uv/), install the locked dependencies once. Installation downloads packages from PyPI.

```sh
uv sync --locked --python 3.12
```

Run all three cases offline. No API key or model server is needed.

```sh
uv run --locked --offline python main.py
```

```jsonl
{"case":"pass","route":"draft","reason":"Recorded PASS","risk":0.0,"draft":"Thanks for reaching out. We'll follow up shortly.","writer_calls":1}
{"case":"flagged","route":"review","reason":"Recorded BLOCK (canary_compromise, instruction_echo, persona_shift)","risk":1.0,"draft":null,"writer_calls":0}
{"case":"unavailable","route":"hold","reason":"Simulated inspection outage","risk":null,"draft":null,"writer_calls":0}
```

The pass and flagged cases use the bundled `clean` and `c1-05` captures as synthetic ticket inputs. The unavailable case simulates an outage before replay. An actual replay verification failure also takes the hold route. The mock writer returns a fixed draft in memory. Review and hold are state values that a support system could act on. Replay demonstrates routing on these captures and makes no live model calls.

## Test

```sh
uv run --locked --offline python -m unittest -v
```
