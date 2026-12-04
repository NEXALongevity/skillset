#!/usr/bin/env python3
"""Check visa policy expiration dates and dataset freshness across the repo.

Usage: python3 scripts/check_freshness.py [--warn-days 30] [--stale-days 90] [--fail-on-warn]
"""
import argparse
import datetime
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--warn-days", type=int, default=30, help="Flag visa valid_until within N days")
    ap.add_argument("--stale-days", type=int, default=90, help="Flag dataset as_of/verified_on older than N days")
    ap.add_argument("--fail-on-warn", action="store_true", help="Exit with code 2 when warnings exist")
    args = ap.parse_args()

    today = datetime.date.today()
    warnings = []
    info = []

    # 1. Visa policy valid_until checks
    visa_path = ROOT / "mcp/data/visa.json"
    visa = json.loads(visa_path.read_text(encoding="utf-8"))
    expiring = {}
    for entry in visa.get("unilateral_visa_free", []):
        vu = entry.get("valid_until")
        if not vu:
            continue
        dt = datetime.date.fromisoformat(vu)
        days_left = (dt - today).days
        if days_left <= args.warn_days:
            expiring.setdefault((vu, days_left), []).append(entry["country"])

    for (vu, days_left), countries in sorted(expiring.items()):
        if days_left < 0:
            warnings.append(f"EXPIRED ({vu}, {-days_left}d ago): {len(countries)} unilateral visa-free countries ({', '.join(countries[:6])}{'...' if len(countries) > 6 else ''})")
        else:
            warnings.append(f"EXPIRING SOON ({vu}, in {days_left}d): {len(countries)} unilateral visa-free countries ({', '.join(countries[:6])}{'...' if len(countries) > 6 else ''})")

    # 2. MCP JSON datasets freshness
    for fname in ("visa.json", "cost_checklists.json", "verification_channels.json"):
        p = ROOT / "mcp/data" / fname
        d = json.loads(p.read_text(encoding="utf-8"))
        as_of = d.get("as_of") or d.get("verified_on")
        if as_of:
            age = (today - datetime.date.fromisoformat(as_of)).days
            info.append(f"mcp/data/{fname}: as_of={as_of} ({age}d old)")
            if age > args.stale_days:
                warnings.append(f"STALE DATASET mcp/data/{fname}: as_of={as_of} ({age}d > {args.stale_days}d)")

    # 3. Hospital YAML datasets freshness
    for f in sorted((ROOT / "data/hospitals").glob("*.yaml")):
        recs = yaml.safe_load(f.read_text(encoding="utf-8")) or []
        dates = sorted({str(r.get("verified_on", "")) for r in recs if r.get("verified_on")})
        oldest = dates[0] if dates else None
        if oldest:
            age = (today - datetime.date.fromisoformat(oldest)).days
            info.append(f"data/hospitals/{f.name}: {len(recs)} records, oldest verified_on={oldest} ({age}d old)")
            if age > args.stale_days:
                warnings.append(f"STALE HOSPITALS data/hospitals/{f.name}: oldest verified_on={oldest} ({age}d > {args.stale_days}d)")

    print(f"Freshness report ({today.isoformat()}):")
    for line in info:
        print(f"  OK   {line}")
    if warnings:
        print("\nAction required:")
        for w in warnings:
            print(f"  WARN {w}")
        if args.fail_on_warn:
            sys.exit(2)
    else:
        print("\nAll datasets and visa policies are fresh.")


if __name__ == "__main__":
    main()
