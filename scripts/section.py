"""Generates the small terminal-style section headings (links, projects, stack...)."""
import sys

TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="60" viewBox="0 0 1000 60" role="img" aria-label="{label}">
  <style>
    .mono {{ font-family: 'Fira Code', 'JetBrains Mono', Consolas, 'Courier New', monospace; }}
    .caret {{ animation: blink 1s step-end infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
  </style>
  <text x="12" y="38" class="mono" font-size="22"><tspan fill="#5ABDFF">~ $</tspan> <tspan fill="#e6edf3" font-weight="700">{cmd}</tspan> <tspan fill="#FF8888"># {comment}</tspan></text>
  <rect x="{caret_x}" y="20" width="10" height="24" fill="#5ABDFF" class="caret"/>
  <line x1="12" y1="54" x2="988" y2="54" stroke="#1f3a52" stroke-width="2" stroke-dasharray="6 6"/>
</svg>
"""

SECTIONS = {
    "links":    ("cat links.txt",     "come say hi"),
    "stats":    ("git log --stats",   "numbers go up"),
    "projects": ("ls ~/projects",     "things i made"),
    "stack":    ("cat stack.yml",     "tools of the trade"),
}

for name, (cmd, comment) in SECTIONS.items():
    # approx 13.2px per char at 22px Fira Code
    text_len = len("~ $ ") + len(cmd) + 1 + len("# ") + len(comment)
    caret_x = 12 + int(text_len * 13.25) + 8
    svg = TEMPLATE.format(label=f"{cmd} — {comment}", cmd=cmd, comment=comment, caret_x=caret_x)
    with open(f"{sys.argv[1]}/{name}.svg", "w") as f:
        f.write(svg)
