"""Parse the `HEX` table of the cards' palette.ts.

Run as `python3 tools/palette.py <palette.ts>` to print the palette as sorted,
indented JSON.
"""

import json
import re
import sys
from pathlib import Path


def kebab(token):
    return re.sub(r"[A-Z]", lambda m: "-" + m.group(0).lower(), token)


def read_palette(path):
    """The `HEX` table of palette.ts as {"boberopia-<kebab>": "#RRGGBB"}."""
    source = Path(path).read_text()
    block = re.search(r"const HEX = \{(.*?)\} as const;", source, re.S)
    if not block:
        raise ValueError("HEX table not found in palette.ts")
    pairs = re.findall(r"^\s*(\w+): '(#[0-9A-Fa-f]{6})',", block.group(1), re.M)
    if not pairs:
        raise ValueError("no colours parsed from palette.ts")
    # Every token line must parse; a value not written as '#RRGGBB' must not vanish silently.
    token_lines = re.findall(r"^\s*\w+:", block.group(1), re.M)
    if len(token_lines) != len(pairs):
        raise ValueError("a HEX token in palette.ts is not a '#RRGGBB' literal")
    return {f"boberopia-{kebab(token)}": hex_ for token, hex_ in pairs}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: palette.py <palette.ts>")
    print(json.dumps(read_palette(sys.argv[1]), indent=2, sort_keys=True))
