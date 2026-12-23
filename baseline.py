"""Character-level Arabic to Arabizi rule baseline from the two generator runs."""
import json
from pathlib import Path
import sys

CMAP = json.loads(Path(__file__).with_name("character_map.json").read_text(encoding="utf-8"))


def rule_translit(t):
    """Apply the original code point mapping, preserving unknown characters."""
    return ''.join(CMAP.get(ch, ch) for ch in str(t))


if __name__ == "__main__":
    for line in sys.stdin:
        sys.stdout.write(rule_translit(line))
