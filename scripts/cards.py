"""Project cards, tech stack card and footer, all in the Cinnamoroll palette."""
import sys
from html import escape

OUT = sys.argv[1]
FONT = "'Fira Code', 'JetBrains Mono', Consolas, 'Courier New', monospace"

CARD = """<svg xmlns="http://www.w3.org/2000/svg" width="490" height="170" viewBox="0 0 490 170" role="img" aria-label="{name} — {desc}">
  <style>
    .mono {{ font-family: {font}; }}
    .card {{ transition: all .2s; }}
  </style>
  <rect x="2" y="2" width="486" height="166" rx="16" fill="#11161f" stroke="#1f3a52" stroke-width="2"/>
  <clipPath id="c"><rect x="2" y="2" width="486" height="166" rx="16"/></clipPath>
  <rect x="2" y="2" width="8" height="166" fill="{accent}" clip-path="url(#c)"/>
  <text x="30" y="44" class="mono" font-size="22" font-weight="700" fill="#e6edf3">{emoji} {name}</text>
  <text x="30" y="80" class="mono" font-size="14" fill="#b5c0cc">{line1}</text>
  <text x="30" y="102" class="mono" font-size="14" fill="#b5c0cc">{line2}</text>
  {pills}
  <text x="462" y="44" text-anchor="end" class="mono" font-size="18" fill="{accent}">&#8599;</text>
</svg>
"""

def pills(tags, y=126, x=30):
    out = []
    for t in tags:
        w = len(t) * 8 + 20
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="13" fill="#0d1117" stroke="#1f3a52"/>'
                   f'<text x="{x + w/2}" y="{y+18}" text-anchor="middle" class="mono" font-size="12" fill="#5ABDFF">{escape(t)}</text>')
        x += w + 8
    return "\n  ".join(out)

PROJECTS = [
    # file, emoji, name, desc line 1, desc line 2, tags, accent
    ("card-cinnamonroll-cute", "&#9729;", "cinnamonroll-cute",
     "A cute, cloud-soft little project", "starring everyone's favourite puppy.",
     ["Python", "cute"], "#5ABDFF"),
    ("card-hammie-shop", "&#128057;", "hammie-shop",
     "A tiny online shop for hamster things,", "complete with a storefront front page.",
     ["Python", "web shop"], "#FF8888"),
]

for f, emoji, name, l1, l2, tags, accent in PROJECTS:
    svg = CARD.format(font=FONT, name=escape(name), desc=escape(f"{l1} {l2}"), emoji=emoji,
                      line1=escape(l1), line2=escape(l2), pills=pills(tags), accent=accent)
    open(f"{OUT}/{f}.svg", "w").write(svg)

# ---- tech stack card ----
STACK = [
    ("languages", ["Python", "R", "Julia", "JavaScript", "SQL", "Bash", "JSON"], "#5ABDFF"),
    ("data",      ["pandas", "NumPy", "SymPy", "scikit-learn", "NetworkX"], "#FF8888"),
    ("ml",        ["PyTorch", "TensorFlow", "Keras"], "#A8DEFF"),
    ("plots",     ["Matplotlib", "seaborn"], "#FFC4C4"),
    ("tools",     ["VS Code", "Git", "Linux", "macOS", "HPC"], "#CC9871"),
]
rows = []
y = 92
for key, items, color in STACK:
    rows.append(f'<text x="40" y="{y+18}" class="mono" font-size="16" fill="{color}" font-weight="700">{key}:</text>')
    x = 190
    for it in items:
        w = len(it) * 9 + 26
        rows.append(f'<rect x="{x}" y="{y}" width="{w}" height="28" rx="14" fill="#0d1117" stroke="{color}" stroke-width="1.5"/>'
                    f'<text x="{x + w/2}" y="{y+19}" text-anchor="middle" class="mono" font-size="14" fill="#e6edf3">{escape(it)}</text>')
        x += w + 10
    y += 48

alt = "Tech stack: " + "; ".join(f"{k}: " + ", ".join(v) for k, v, _ in STACK)
stack_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{y + 20}" viewBox="0 0 1000 {y + 20}" role="img" aria-label="{alt}">
  <style>.mono {{ font-family: {FONT}; }}</style>
  <rect x="2" y="2" width="996" height="{y + 16}" rx="18" fill="#11161f" stroke="#1f3a52" stroke-width="2"/>
  <text x="40" y="52" class="mono" font-size="16" fill="#7d8590"># stack.yml</text>
  {chr(10).join('  ' + r for r in rows)}
</svg>
"""
open(f"{OUT}/stack-card.svg", "w").write(stack_svg)

# ---- footer ----
footer = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="110" viewBox="0 0 1000 110" role="img" aria-label="Connection closed. Off to get a snack.">
  <style>
    .mono {{ font-family: {FONT}; }}
    .caret {{ animation: blink 1s step-end infinite; }}
    .bob {{ animation: bob 2.4s ease-in-out infinite; transform-origin: center; }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    @keyframes bob {{ 50% {{ transform: translateY(-4px); }} }}
  </style>
  <rect x="2" y="2" width="996" height="106" rx="18" fill="#11161f" stroke="#1f3a52" stroke-width="2"/>
  <text x="40" y="46" class="mono" font-size="16"><tspan fill="#5ABDFF">~ $</tspan> <tspan fill="#e6edf3">logout</tspan></text>
  <text x="40" y="78" class="mono" font-size="16" fill="#7d8590">Connection closed. Off to get a snack.</text>
  <rect x="408" y="64" width="9" height="18" fill="#5ABDFF" class="caret"/>
  <g class="bob" fill="#FFFFFF" fill-opacity="0.9" stroke="#1f3a52" stroke-width="2">
    <path d="M870 70 a18 18 0 0 1 30 -12 a22 22 0 0 1 42 6 a15 15 0 0 1 3 30 h-72 a12 12 0 0 1 -3 -24 z"/>
  </g>
</svg>
"""
open(f"{OUT}/footer.svg", "w").write(footer)