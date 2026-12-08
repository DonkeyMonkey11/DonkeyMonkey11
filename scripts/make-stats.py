#!/usr/bin/env python3
"""Gera assets/stats.svg com dados publicos do perfil.

Uso: python scripts/make-stats.py
Requer o GitHub CLI autenticado (gh auth login).
"""
import json
import subprocess
from pathlib import Path

USER = "DonkeyMonkey11"
OUT = Path(__file__).resolve().parent.parent / "assets" / "stats.svg"


def gh(path):
    out = subprocess.run(["gh", "api", path], capture_output=True, check=True)
    return json.loads(out.stdout.decode("utf-8"))


def main():
    user = gh(f"users/{USER}")
    repos = gh(f"users/{USER}/repos?per_page=100&type=owner")

    public = [r for r in repos if not r["private"]]
    stars = sum(r["stargazers_count"] for r in public)
    langs = {}
    for r in public:
        if r.get("language"):
            langs[r["language"]] = langs.get(r["language"], 0) + 1
    top = max(langs, key=langs.get) if langs else "—"

    cells = [
        ("public repos", str(len(public))),
        ("stars earned", str(stars)),
        ("main language", top),
        ("followers", str(user["followers"])),
    ]

    w, h = 900, 150
    pad = 36
    cw = (w - pad * 2) / len(cells)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">',
        f'<title>{USER} GitHub stats</title>',
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="#0B0B0F" stroke="#26262E"/>',
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="3" rx="1.5" fill="#FF8C00" opacity="0.9"/>',
    ]
    for i, (label, value) in enumerate(cells):
        cx = pad + cw * i + cw / 2
        parts.append(
            f'<text x="{cx:.0f}" y="70" text-anchor="middle" fill="#FF8C00" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" '
            f'font-size="34" font-weight="600">{value}</text>'
        )
        parts.append(
            f'<text x="{cx:.0f}" y="100" text-anchor="middle" fill="#8A8A96" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" '
            f'font-size="13">{label}</text>'
        )
        if i:
            x = pad + cw * i
            parts.append(f'<line x1="{x:.0f}" y1="42" x2="{x:.0f}" y2="120" stroke="#1E1E26"/>')
    parts.append(
        f'<text x="{pad}" y="132" fill="#4A4A55" '
        f'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" '
        f'font-size="11">snapshot · github.com/{USER}</text>'
    )
    parts.append("</svg>")

    OUT.write_text("\n".join(parts), encoding="utf-8")
    print(f"wrote {OUT} ({len(public)} repos, {stars} stars, {top})")


if __name__ == "__main__":
    main()
