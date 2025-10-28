#!/usr/bin/env python3
"""Fetch geographic coordinates for place names using OpenStreetMap Nominatim."""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.parse
import urllib.request
from typing import Iterable, List, Dict, Any


DEFAULT_USER_AGENT = "BlindMapQuizGeocoder/1.0 (contact@example.com)"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Look up latitude/longitude pairs for one or more place names.",
        epilog=(
            "Names can be provided as positional arguments or via STDIN (one per line). "
            "Requests are rate-limited with the --delay option to respect the Nominatim usage policy."
        ),
    )
    parser.add_argument(
        "names",
        nargs="*",
        help="Place names to geocode. If omitted, names are read from STDIN (one per line).",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=1.0,
        help="Seconds to wait between requests (default: 1.0).",
    )
    parser.add_argument(
        "--user-agent",
        default=DEFAULT_USER_AGENT,
        help="Custom User-Agent string to include in requests.",
    )
    parser.add_argument(
        "--countrycodes",
        help="Optional comma-separated list of ISO country codes to bias searches (e.g., 'cz,de,at').",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=1,
        help="Maximum number of results to return per query (default: 1).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as newline-delimited JSON instead of a table.",
    )
    return parser.parse_args()


def iter_names(args: argparse.Namespace) -> Iterable[str]:
    if args.names:
        for name in args.names:
            yield name
    else:
        for line in sys.stdin:
            stripped = line.strip()
            if stripped:
                yield stripped


def geocode_name(name: str, args: argparse.Namespace) -> Dict[str, Any]:
    params = {"format": "jsonv2", "q": name, "limit": args.limit}
    if args.countrycodes:
        params["countrycodes"] = args.countrycodes
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(params)

    request = urllib.request.Request(url, headers={"User-Agent": args.user_agent})
    try:
        with urllib.request.urlopen(request) as response:
            payload = response.read().decode("utf-8")
    except Exception as exc:  # pragma: no cover - convenience for CLI usage
        return {"query": name, "error": f"Request failed: {exc}"}

    try:
        data = json.loads(payload)
    except json.JSONDecodeError as exc:  # pragma: no cover - unexpected response
        return {"query": name, "error": f"Invalid JSON: {exc}"}

    if not data:
        return {"query": name, "error": "No results"}

    best = data[0]
    result = {
        "query": name,
        "lat": float(best["lat"]),
        "lng": float(best["lon"]),
        "display_name": best.get("display_name"),
    }
    if args.limit > 1:
        result["alternatives"] = data[1:]
    return result


def print_table(results: List[Dict[str, Any]]) -> None:
    columns = ["query", "lat", "lng", "display_name", "error"]
    widths = {col: len(col) for col in columns}

    for item in results:
        for col in columns:
            val = item.get(col, "")
            widths[col] = max(widths[col], len(f"{val}"))

    header = " | ".join(col.upper().ljust(widths[col]) for col in columns)
    separator = "-+-".join("-" * widths[col] for col in columns)
    print(header)
    print(separator)

    for item in results:
        row = []
        for col in columns:
            val = item.get(col, "")
            row.append(f"{val}".ljust(widths[col]))
        print(" | ".join(row))



def main() -> int:
    args = parse_args()
    names = list(iter_names(args))

    if not names:
        print("No place names provided.", file=sys.stderr)
        return 1

    results: List[Dict[str, Any]] = []
    for idx, name in enumerate(names):
        if idx:
            time.sleep(max(args.delay, 0))
        results.append(geocode_name(name, args))

    if args.json:
        for item in results:
            print(json.dumps(item, ensure_ascii=False))
    else:
        print_table(results)
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
