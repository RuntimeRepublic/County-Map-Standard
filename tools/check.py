#!/usr/bin/env python3
"""County Map Standard checker (CC0). Usage: python3 tools/check.py FILE.json [FILE.json ...]

Checks a county-map-report/1 file against the standard: the format and required fields, official https links,
FIPS and state agree, numbers are numbers, and no personal data. Standard library only, so anyone can run it.
It does not check the facts: a second person does that with the verifier checklist in SPEC.md.
"""
import json, re, sys

KINDS = {"city", "unsd", "township", "fire", "library", "recreation", "cemetery", "drainage", "watershed",
         "hospital", "improvement", "industrial", "other"}
TOP = ["format", "state", "county", "fips", "checked", "levy_year", "verdict", "budget_source", "gis",
       "countywide", "districts", "missing", "by"]
OPTIONAL = ["review"]
LEVY = {"name", "kind", "id", "mills", "source", "unverified", "note"}
# USPS code -> state FIPS (50 states, DC, PR).
STATE_FIPS = {"AL": "01", "AK": "02", "AZ": "04", "AR": "05", "CA": "06", "CO": "08", "CT": "09", "DE": "10", "DC": "11",
    "FL": "12", "GA": "13", "HI": "15", "ID": "16", "IL": "17", "IN": "18", "IA": "19", "KS": "20", "KY": "21", "LA": "22",
    "ME": "23", "MD": "24", "MA": "25", "MI": "26", "MN": "27", "MS": "28", "MO": "29", "MT": "30", "NE": "31", "NV": "32",
    "NH": "33", "NJ": "34", "NM": "35", "NY": "36", "NC": "37", "ND": "38", "OH": "39", "OK": "40", "OR": "41", "PA": "42",
    "RI": "44", "SC": "45", "SD": "46", "TN": "47", "TX": "48", "UT": "49", "VT": "50", "VA": "51", "WA": "53", "WV": "54",
    "WI": "55", "WY": "56", "PR": "72"}
# Things that must never appear: street addresses, parcel-style numbers, emails, phone numbers.
PERSONAL = [
    (re.compile(r"\b\d{2,6}\s+[NSEW]?\.?\s*[A-Za-z]+\s+(st|street|ave|avenue|rd|road|dr|drive|ct|court|ln|lane|blvd|way)\b", re.I), "a street address"),
    (re.compile(r"\b\d{3}-\d{2,3}-\d{2,4}(-\d+)+\b"), "a parcel-style number"),
    (re.compile(r"[^@\s/]+@[^@\s]+\.[a-z]{2,}", re.I), "an email address"),
    (re.compile(r"\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b"), "a phone number"),
]


def check(d):
    err = []
    if not isinstance(d, dict):
        return ["the file is not a JSON object"]
    for k in TOP:
        if k not in d:
            err.append(f"missing field: {k}")
    for k in d:
        if k not in TOP and k not in OPTIONAL:
            err.append(f"unknown field: {k}")
    if d.get("format") != "county-map-report/1":
        err.append('format must be "county-map-report/1"')
    st, fips = str(d.get("state", "")), str(d.get("fips", ""))
    if st not in STATE_FIPS:
        err.append("state must be a two-letter USPS code")
    if not re.fullmatch(r"\d{5}", fips):
        err.append("fips must be five digits")
    elif st in STATE_FIPS and fips[:2] != STATE_FIPS[st]:
        err.append(f"fips {fips} is not in {st} (state code {STATE_FIPS[st]})")
    for k, pat in (("checked", r"\d{4}-\d{2}-\d{2}"), ("levy_year", r"\d{4}")):
        if not re.fullmatch(pat, str(d.get(k, ""))):
            err.append(f"{k} has the wrong form")
    if d.get("verdict") not in ("can-be-mapped", "cant-be-mapped-yet"):
        err.append('verdict must be "can-be-mapped" or "cant-be-mapped-yet"')
    if not str(d.get("budget_source", "")).startswith("https://"):
        err.append("budget_source must be an https link")
    if d.get("gis") is not None and not str(d.get("gis")).startswith("https://"):
        err.append("gis must be an https link or null")
    if not str(d.get("by", "")).strip():
        err.append("by (call sign) is empty")
    for group in ("countywide", "districts"):
        rows = d.get(group)
        if not isinstance(rows, list):
            err.append(f"{group} must be a list")
            continue
        for i, r in enumerate(rows):
            where = f"{group}[{i}]"
            if not isinstance(r, dict):
                err.append(f"{where} is not an object")
                continue
            for k in r:
                if k not in LEVY:
                    err.append(f"{where}: unknown field {k}")
            for k in ("name", "mills", "source", "unverified"):
                if k not in r:
                    err.append(f"{where}: missing {k}")
            if group == "districts" and r.get("kind") not in KINDS:
                err.append(f"{where}: kind must be one of {', '.join(sorted(KINDS))}")
            m = r.get("mills")
            if m is not None and (isinstance(m, bool) or not isinstance(m, (int, float)) or m < 0):
                err.append(f"{where}: mills must be a number 0 or more, or null")
            if not str(r.get("source", "")).startswith("https://"):
                err.append(f"{where}: source must be an https link")
            if not isinstance(r.get("unverified"), bool):
                err.append(f"{where}: unverified must be true or false")
    rv = d.get("review")
    if rv is not None:
        if not isinstance(rv, dict) or rv.get("level") not in (1, 2, 3, 4):
            err.append("review.level must be 1, 2, 3 or 4")
        elif rv.get("level", 1) >= 2 and not (rv.get("verified_by") and rv.get("verified_on")):
            err.append("a level 2 or higher review needs verified_by and verified_on")
    if d.get("verdict") == "can-be-mapped" and not d.get("districts") and not d.get("countywide"):
        err.append("a can-be-mapped report needs at least one levy")
    if d.get("verdict") == "cant-be-mapped-yet" and not str(d.get("missing", "")).strip():
        err.append("a cant-be-mapped-yet report must say what is missing")
    text = json.dumps({k: v for k, v in d.items() if k not in ("budget_source", "gis", "review")})
    text = re.sub(r'"source": "[^"]*"', "", text)
    for pat, what in PERSONAL:
        if pat.search(text):
            err.append(f"looks like it contains {what}: remove personal data")
    return err


def main(paths):
    bad = 0
    for p in paths:
        try:
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
        except Exception as e:  # noqa: BLE001
            print(f"FAIL {p}: not valid JSON ({e})")
            bad += 1
            continue
        err = check(d)
        if err:
            bad += 1
            print(f"FAIL {p}")
            for e in err:
                print(f"  - {e}")
        else:
            n = len(d.get("districts", [])) + len(d.get("countywide", []))
            print(f"ok   {p}: {d['county']}, {d['state']} ({d['fips']}), {n} levies, {d['verdict']}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) if len(sys.argv) > 1 else (print(__doc__) or 2))
