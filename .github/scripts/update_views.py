#!/usr/bin/env python3
"""Refresh assets/views.svg with the live komarev profile-view counter."""
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "views.svg"
# "Walkoude" is the counter key used by the original profile README (keeps the accumulated count).
COUNTER_URL = "https://komarev.com/ghpvc/?username=Walkoude&style=flat-square&color=000000"

TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="92" viewBox="0 0 1280 92" role="img" aria-label="Profile views: {count}">
  <rect width="1280" height="92" fill="#000000"/>
  <text x="640" y="57" text-anchor="middle" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif" font-size="25" font-weight="600" letter-spacing="6" fill="#8b929c">PROFILE VIEWS<tspan fill="#3b4048" dx="22">/</tspan><tspan fill="#fafafa" dx="22" font-size="31" letter-spacing="1.5" font-weight="700">{count}</tspan></text>
</svg>
"""


def fetch_count(timeout=20):
    req = urllib.request.Request(
        COUNTER_URL,
        headers={"User-Agent": "Mozilla/5.0 (profile-readme views updater)"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        svg = r.read().decode("utf-8", "replace")
    nums = re.findall(r">([\d,]+)</text>", svg)
    if not nums:
        raise ValueError("counter value not found in komarev response")
    return max(nums, key=len)


def main():
    try:
        count = fetch_count()
    except Exception as e:  # keep the previous band if the counter is unreachable
        print("counter fetch failed, keeping current svg:", e)
        return 0
    svg = TEMPLATE.format(count=count)
    old = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if old == svg:
        print("views unchanged:", count)
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(svg, encoding="utf-8", newline="\n")
    print("views updated:", count)
    return 0


if __name__ == "__main__":
    sys.exit(main())
