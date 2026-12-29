# County Map Standard

An open, national standard for mapping a county's property taxes: **every government that taxes a spot, its levy, and an official source.** Anyone can do the work, anyone can check it, and anyone can use it, even just for themselves.

**License: CC0 1.0 (public domain).** Use it for anything, no permission needed.

| File | What it is |
|---|---|
| [SPEC.md](SPEC.md) | The standard: what a county map is, the four levels, the file format, the rules and the verifier checklist |
| [PROMPT.md](PROMPT.md) | The prompt to paste into your own AI to research a county |
| [schema/county-map-report-1.schema.json](schema/county-map-report-1.schema.json) | JSON Schema for the file |
| [tools/check.py](tools/check.py) | Checker (Python, no installs): `python3 tools/check.py FILE.json` |
| [examples/KS-20173-sedgwick.json](examples/KS-20173-sedgwick.json) | Reference example: Sedgwick County, Kansas, 2026 |
| `reports/<STATE>/` | Submitted county reports (checked automatically on every pull request) |

## Four levels

1. **Research**: every levying government with its mills and an official source; passes the checker.
2. **Verified**: a second person signs off using the checklist.
3. **Boundaries**: district boundaries are mapped, so "who taxes this spot" works anywhere in the county.
4. **Machine-ready**: the government publishes it itself, in an open API (and ideally MCP).

## How to map a county

1. Copy the prompt in [PROMPT.md](PROMPT.md) into your own AI and fill in the county, state and FIPS code.
2. Save the JSON your AI gives you and run the checker until it says `ok`.
3. Keep it for yourself, or open a pull request adding it to `reports/<STATE>/`, where a second person can verify it.

No personal data, ever: the standard maps governments, not people.

For entertainment and educational purposes only. Not legal or tax advice.
