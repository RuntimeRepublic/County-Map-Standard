# County Map Standard, version 1

**Status:** version 1, 2026-12-29. **License:** CC0 1.0 (public domain). Anyone may use, copy, change and build on this standard and on data made with it, for any purpose, without asking.

For entertainment and educational purposes only. Not legal or tax advice. Information is valid only as of the date it was last checked.

## 1. What a county map is

A county map answers one question for any spot in a county: **which governments tax this spot, how much, and where does it say so?**

It lists every government that levies property tax in the county (the county itself, cities, townships, school districts, and special districts such as fire, library, drainage and hospital districts), each with its levy in mills and a link to the official source.

## 2. Which counties

Every county and county equivalent in the United States, identified by its **5-digit FIPS code** (2 digits for the state, 3 for the county). County equivalents include Louisiana parishes, Alaska boroughs and census areas, and the independent cities of Virginia and other states. Where a state has no county government (for example Connecticut and Rhode Island), the FIPS county area is still used and the levying towns are listed as districts of kind `city` or `other`.

## 3. Levels

A county is at the highest level it fully meets. Each level includes the ones below it.

| Level | Name | Means |
|---|---|---|
| 1 | Research | A `county-map-report/1` file that passes the checker: every levying government with its mills and an official https source. |
| 2 | Verified | A second person (not the researcher) has worked through the verifier checklist (section 6) and signed off by call sign. |
| 3 | Boundaries | The district boundaries are in a map file, so "who taxes this spot" can be answered for any point. |
| 4 | Machine-ready | The government itself publishes its levies and boundaries in a form software can read (an open API), ideally also one AI assistants can use directly (MCP). |

A report whose verdict is `cant-be-mapped-yet` is still useful: it is the proof of what is missing, and it is the first step toward level 4.

## 4. The file: `county-map-report/1`

One JSON file per county per levy year, named `<STATE>-<FIPS>-<county>.json` (lower-case county, hyphens for spaces). The exact rules are in [`schema/county-map-report-1.schema.json`](schema/county-map-report-1.schema.json). In short:

| Field | Rule |
|---|---|
| `format` | `"county-map-report/1"` |
| `state` | Two-letter USPS code |
| `county` | Name without the word County |
| `fips` | Five digits; the first two match the state |
| `checked` | Date the facts were last checked, `YYYY-MM-DD` |
| `levy_year` | The tax year of the levies |
| `verdict` | `can-be-mapped` or `cant-be-mapped-yet` |
| `budget_source` | Official https link to the levies or budget |
| `gis` | Official https link to boundaries, or `null` |
| `countywide` | Levies that apply everywhere in the county (state, county) |
| `districts` | Every other levying government, each with a `kind` |
| `missing` | What is missing (required when the verdict is `cant-be-mapped-yet`) |
| `by` | Call sign of the researcher (add the AI used, for example `Longbow (AI: Grok)`) |
| `review` | Optional: `level` (1 to 4), `issue` (review thread link), `verified_by`, `verified_on`, `notes`. Level 2 or higher needs `verified_by` and `verified_on`. |

Each levy has `name`, `mills` (a number exactly as the source shows, or `null` if it levies nothing that year), `source` (https), `unverified` (true or false), and optionally `kind`, `id` (the county's own district number) and `note`.

`kind` is one of: `city`, `unsd` (school district), `township`, `fire`, `library`, `recreation`, `cemetery`, `drainage`, `watershed`, `hospital`, `improvement`, `industrial`, `other`.

A full example: [`examples/KS-20173-sedgwick.json`](examples/KS-20173-sedgwick.json) (Sedgwick County, Kansas, 2026 levies, 119 levying bodies).

## 5. Rules

1. **Official sources only.** Every levy links to a government source. Anything not confirmed is marked `"unverified": true`.
2. **No personal data.** No owner names, street addresses, parcel numbers, emails, phone numbers or anyone's own tax amounts. The standard maps governments, not people.
3. **Call signs only.** The researcher and verifier are named by call sign.
4. **Exact numbers.** Mills are copied exactly; no rounding, no estimates.
5. **One county, one year, one file.**

## 6. Verifier checklist (level 2)

- [ ] The checker passes (`python3 tools/check.py <file>`).
- [ ] Every link opens and is an official government source.
- [ ] The levies are for the stated `levy_year`.
- [ ] Each mills figure matches the source exactly.
- [ ] No levying government in the source is missing from the file.
- [ ] The GIS or API link, if any, is public and shows taxing district boundaries.
- [ ] No personal data.
- [ ] The verdict follows from the evidence.

The verifier records the sign-off (call sign and date) where the file is kept, for example as a review on the pull request that adds it.

## 7. Using it for yourself

You do not need anyone's permission or an account. Run the prompt in [PROMPT.md](PROMPT.md) with your own AI, save the JSON, and run the checker on your own computer. Keep it private, share it with your neighbors, or submit it here. The format is the same either way.

## 8. Where maps are kept

- This repository holds the standard, the checker and reference examples (`examples/`). Reports for any county can be submitted to `reports/<STATE>/` by pull request; the checker runs on every pull request.
- State groups may keep their own hubs (for example [RuntimeRepublic/Kansas-Property-Tax](https://github.com/RuntimeRepublic/Kansas-Property-Tax)) that use this format.

## 9. Changes to the standard

The format is versioned (`county-map-report/1`). Changes that would break existing files get a new version number; old versions stay valid. Propose changes as an issue.
