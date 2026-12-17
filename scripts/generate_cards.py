"""Generate the SVG cards used in README.md, in a dark and a light variant.

Run from the repo root:  python3 scripts/generate_cards.py
Edit ABOUT, LANGUAGES, STACK and PROJECTS below, then re-run.
README.md picks the variant matching the viewer's GitHub theme with <picture>.
"""

import hashlib
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "cards"

MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

# Colours follow GitHub's own dark and light palettes so the cards sit in the page.
THEMES = {
    "dark": dict(bg="#0d1117", border="#30363d", chip="#161b22", track="#21262d",
                 accent="#3fb950", muted="#7d8590", text="#9da7b3", bright="#f0f6fc"),
    "light": dict(bg="#ffffff", border="#d0d7de", chip="#f6f8fa", track="#eaeef2",
                  accent="#1a7f37", muted="#59636e", text="#424a53", bright="#1f2328"),
}

ABOUT = {
    "name": "Zachary Yuan",
    "tagline": "Applied Math · Computer Science · Neuroscience",
    "where": "BROWN UNIVERSITY",
    "rows": [
        ("now", "Neural decoding, brain-computer interfaces and neural dynamics models"),
        ("also", "Lap-time simulation for Brown Formula Racing"),
        ("likes", "Writing code and solving logic puzzles"),
    ],
}

# Share of code bytes across my own (non-fork) GitHub repos, Jupyter outputs excluded.
LANGUAGES = [
    ("Python", "#3776AB", 36.4),
    ("TypeScript", "#3178C6", 22.8),
    ("JavaScript", "#E5C61A", 12.1),
    ("Kotlin", "#7F52FF", 10.7),
    ("Dart", "#00B4AB", 4.6),
    ("C++", "#F34B7D", 4.4),
    ("MATLAB", "#E16737", 4.0),
    ("CSS", "#663399", 2.3),
    ("Other", "#8b949e", 2.7),
]

# (name, badge colour, badge text colour, badge label)
STACK = [
    ("Python", "#3776AB", "#FFD43B", "Py"),
    ("TypeScript", "#3178C6", "#fff", "TS"),
    ("JavaScript", "#F7DF1E", "#0f172a", "JS"),
    ("Kotlin", "#7F52FF", "#fff", "Kt"),
    ("Java", "#E76F00", "#fff", "J"),
    ("C++", "#00599C", "#fff", "C+"),
    ("C", "#A8B9CC", "#0f172a", "C"),
    ("Go", "#00ADD8", "#fff", "Go"),
    ("OCaml", "#EC6813", "#fff", "ml"),
    ("Dart", "#0175C2", "#fff", "D"),
    ("MATLAB", "#E16737", "#fff", "M"),
    ("React", "react", None, None),
    ("Next.js", "#111827", "#fff", "N"),
    ("Preact", "#673AB8", "#fff", "P"),
    ("Node.js", "#339933", "#fff", "N"),
    ("Hono", "#E36002", "#fff", "H"),
    ("Tailwind CSS", "#38BDF8", "#0f172a", "tw"),
    ("Vite", "#646CFF", "#FFD62E", "V"),
    ("FastAPI", "#009688", "#fff", "F"),
    ("Flutter", "#02569B", "#54C5F8", "F"),
    ("Jetpack Compose", "#4285F4", "#fff", "JC"),
    ("Firebase", "#FFCA28", "#0f172a", "Fb"),
    ("PyTorch", "#EE4C2C", "#fff", "PT"),
    ("scikit-learn", "#F7931E", "#fff", "sk"),
    ("NumPy", "#013243", "#4DABCF", "np"),
    ("MuJoCo", "#1f6feb", "#fff", "Mj"),
    ("Cloudflare Workers", "#F38020", "#fff", "CF"),
    ("AWS Amplify", "#FF9900", "#0f172a", "A"),
    ("Docker", "#2496ED", "#fff", "Dk"),
    ("Git", "#F05032", "#fff", "G"),
]

FOCUS = "Neuroscience &amp; ML · Full-stack web · Mobile &amp; Wear OS · Motorsport simulation"

# (title, description, tags, language, language colour)
PROJECTS = [
    ("Postmark",
     "Read receipts and link-click tracking for Gmail: an MV3 extension plus its own server.",
     "Chrome MV3 · Hono · Cloudflare", "TypeScript", "#3178C6"),
    ("perennial",
     "Android and Wear OS app that uses smartwatch sensors to help track chronic pain.",
     "Compose · Wear OS · Firebase", "Kotlin", "#7F52FF"),
    ("Syntho-Limb",
     "Brain-computer interface that decodes fMRI motor intent to drive a robotic arm.",
     "PyTorch · LSTM · MuJoCo", "Python", "#3776AB"),
    ("BFR LapSim",
     "Lap-time simulator for Brown Formula Racing: a Flutter app over a MATLAB solver.",
     "Flutter · MATLAB · fl_chart", "Dart", "#00B4AB"),
]


def text(x, y, s, size, fill, family=MONO, weight=None, anchor=None, spacing=None):
    extra = ""
    if weight:
        extra += f' font-weight="{weight}"'
    if anchor:
        extra += f' text-anchor="{anchor}"'
    if spacing:
        extra += f' letter-spacing="{spacing}"'
    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}"{extra} fill="{fill}">{s}</text>'


def frame(w, h, label, t, body):
    return "\n  ".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">',
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{t["bg"]}" stroke="{t["border"]}"/>',
        *body,
    ]) + "\n</svg>\n"


def header(left, right, t, x0=28, x1=812):
    """Section title in the top left, three window dots in the top right."""
    out = [text(x0, 30, left, 11.5, t["accent"], weight=700, spacing=1.4)]
    if right:
        out.append(text(x1 - 50, 30, right, 10.5, t["muted"], anchor="end", spacing=0.6))
    for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        out.append(f'<circle cx="{x1 - 32 + i * 14}" cy="26" r="4" fill="{c}" opacity="0.85"/>')
    return out


def badge(x, y, colour, fg, label):
    if colour == "react":
        return (f'<g transform="translate({x} {y})"><rect width="14" height="14" rx="3" fill="#20232a"/>'
                '<g transform="translate(0.5 0.5) scale(0.82)"><circle cx="8" cy="8" r="1.4" fill="#61DAFB"/>'
                + "".join(f'<ellipse cx="8" cy="8" rx="6.6" ry="2.4" fill="none" stroke="#61DAFB" stroke-width="1.1" transform="rotate({r} 8 8)"/>' for r in (0, 60, 120))
                + "</g></g>")
    size = 7.5 if len(label) > 1 else 9
    return (f'<g transform="translate({x} {y})"><rect width="14" height="14" rx="3" fill="{colour}"/>'
            f'<text x="7" y="10.3" text-anchor="middle" font-family="{MONO}" font-size="{size}" font-weight="700" fill="{fg}">{escape(label)}</text></g>')


def about_svg(t):
    W = 840
    out = header("&gt; WHOAMI", ABOUT["where"], t)
    out.append(text(28, 66, escape(ABOUT["name"]), 24, t["bright"], SANS, 700))
    out.append(text(28, 88, escape(ABOUT["tagline"]), 12, t["accent"]))
    out.append(f'<line x1="28" y1="104" x2="812" y2="104" stroke="{t["border"]}" stroke-dasharray="3 4"/>')
    y = 128
    for key, val in ABOUT["rows"]:
        out.append(f'<text x="28" y="{y}" font-family="{MONO}" font-size="12" fill="{t["muted"]}">'
                   f'<tspan fill="{t["accent"]}">$</tspan> {key}<tspan x="110" fill="{t["bright"]}">{escape(val)}</tspan></text>')
        y += 22
    return frame(W, y + 4, "About Zachary Yuan", t, out)


def stack_svg(t):
    W, L, R = 840, 28, 812
    out = header("&gt; TECH STACK", f"{len(LANGUAGES) - 1} LANGUAGES · {len(STACK)} TOOLS", t)
    out.append(f'<defs><clipPath id="bar"><rect x="{L}" y="46" width="{R - L}" height="8" rx="4"/></clipPath></defs>')
    bar, x = [], L
    for i, (_, col, pct) in enumerate(LANGUAGES):
        w = round((R - L) * pct / 100) if i < len(LANGUAGES) - 1 else R - x
        bar.append(f'<rect x="{x}" y="46" width="{w}" height="8" fill="{col}"/>')
        x += w + 0
    out.append(f'<rect x="{L}" y="46" width="{R - L}" height="8" rx="4" fill="{t["track"]}"/>')
    out.append(f'<g clip-path="url(#bar)">{"".join(bar)}</g>')
    col_w = (R - L) / 4
    for i, (name, col, pct) in enumerate(LANGUAGES):
        cx, cy = L + (i % 4) * col_w, 66 + (i // 4) * 22
        out.append(f'<circle cx="{cx + 5:.0f}" cy="{cy + 6}" r="5" fill="{col}"/>')
        out.append(f'<text x="{cx + 18:.0f}" y="{cy + 10}" font-family="{MONO}" font-size="11.5" fill="{t["bright"]}">'
                   f'{name} <tspan fill="{t["muted"]}">{pct}%</tspan></text>')
    y = 66 + ((len(LANGUAGES) + 3) // 4) * 22 + 10
    x = L
    for name, colour, fg, label in STACK:
        w = max(70, 36 + 7 * len(name))
        if x + w > R:
            x, y = L, y + 32
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="6" fill="{t["chip"]}" stroke="{t["border"]}"/>')
        out.append(badge(x + 8, y + 6, colour, fg, label))
        out.append(text(x + 27, y + 17, escape(name), 11, t["bright"], weight=600))
        x += w + 8
    y += 26 + 24
    out.append(f'<text x="{L}" y="{y}" font-family="{MONO}" font-size="11" fill="{t["muted"]}">FOCUS: <tspan fill="{t["text"]}">{FOCUS}</tspan></text>')
    return frame(W, y + 18, "Tech stack and languages for ZacharyYW", t, out)


def wrap(s, width=44, lines=2):
    rows, cur = [], ""
    for w in s.split():
        if len(cur) + len(w) + (1 if cur else 0) <= width:
            cur = f"{cur} {w}".strip()
        else:
            rows.append(cur)
            cur = w
    rows.append(cur)
    if len(rows) > lines:
        raise ValueError(f"description too long for {lines} lines: {s!r}")
    return rows


def mix(colour, other, k):
    a = [int(colour[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(other[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * k + y * (1 - k)):02x}" for x, y in zip(a, b))


def identicon(seed, colour, t, dark):
    """8x8 mirrored pixel sprite inside a 64x64 tile, seeded by the project name."""
    h = hashlib.sha256(seed.encode()).digest()
    tile = mix(colour, t["bg"], 0.16)
    second = t["bright"] if dark else mix(colour, "#000000", 0.55)
    out = [f'<rect x="18" y="26" width="64" height="64" rx="10" fill="{tile}" stroke="{mix(colour, t["bg"], 0.35)}"/>']
    for row in range(8):
        for col in range(4):
            bit = h[row * 4 + col]
            if bit % 3:
                fill = colour if bit % 2 else second
                for c in {col, 7 - col}:
                    out.append(f'<rect x="{26 + c * 6}" y="{34 + row * 6}" width="6" height="6" fill="{fill}"/>')
    return out


def project_svg(title, desc, tags, lang, colour, t, dark):
    out = [f'<defs><clipPath id="card"><rect x="1" y="1" width="406" height="122" rx="11.5"/></clipPath></defs>',
           f'<rect x="1" y="1" width="406" height="3" fill="{colour}" opacity="0.9" clip-path="url(#card)"/>']
    out += identicon(title, colour, t, dark)
    out.append(text(98, 34, escape(title), 15, t["bright"], SANS, 700))
    for i, line in enumerate(wrap(desc)):
        out.append(text(98, 55 + 17 * i, escape(line), 12, t["text"], SANS))
    out.append(text(98, 105, escape(tags), 10.5, t["muted"]))
    out.append(f'<circle cx="{390 - round(5.8 * len(lang)) - 10}" cy="101" r="5" fill="{colour}"/>')
    out.append(text(390, 105, lang, 11.5, t["muted"], SANS, anchor="end"))
    return frame(408, 124, f"Project {title}", t, out)


def main():
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    for name, t in THEMES.items():
        dark = name == "dark"
        (OUT / f"about-{name}.svg").write_text(about_svg(t))
        (OUT / f"stack-{name}.svg").write_text(stack_svg(t))
        for i, p in enumerate(PROJECTS, 1):
            (OUT / f"project-{i}-{name}.svg").write_text(project_svg(*p, t, dark))
    print(f"wrote about, stack and {len(PROJECTS)} project cards ({', '.join(THEMES)}) to {OUT}")


if __name__ == "__main__":
    main()
