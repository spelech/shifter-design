#!/usr/bin/env python3
"""Build self-contained HTML + PNG + Animated GIF hub for `shifter-assembly` preview slot."""
from __future__ import annotations

import html
import re
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MD_PATH = REPO / "ASSEMBLY.md"
ASSETS_SRC = REPO / "docs" / "assembly_assets"
HUB_DIR = REPO / "docs" / "assembly_hub"


def inline_md(s: str) -> str:
    # Images first
    def repl_img(m: re.Match) -> str:
        alt, src = m.group(1), m.group(2)
        local_src = src.replace("docs/assembly_assets/", "assets/")
        badge = "ANIMATED GIF" if local_src.endswith(".gif") else "CAD STEP RENDER"
        return (
            f'<figure class="media-card">'
            f'<img src="{html.escape(local_src)}" alt="{html.escape(alt)}" loading="lazy">'
            f'<figcaption><span class="pill">{badge}</span> {html.escape(alt)}</figcaption>'
            f'</figure>'
        )

    s = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl_img, s)
    # Links
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>', s)
    # Code
    s = re.sub(r"`([^`]+)`", lambda m: f"<code>{html.escape(m.group(1))}</code>", s)
    # Bold & italic
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    return s


def md_to_html(md: str) -> str:
    lines = md.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
            continue
        if ln.strip() == "---":
            out.append("<hr>")
            i += 1
            continue
        if ln.startswith("# "):
            out.append(f"<h1>{inline_md(ln[2:].strip())}</h1>")
            i += 1
            continue
        if ln.startswith("## "):
            out.append(f"<h2>{inline_md(ln[3:].strip())}</h2>")
            i += 1
            continue
        if ln.startswith("### "):
            out.append(f"<h3>{inline_md(ln[4:].strip())}</h3>")
            i += 1
            continue
        if ln.startswith("> "):
            q_lines = []
            while i < len(lines) and lines[i].startswith(">"):
                q_lines.append(lines[i].lstrip("> ").strip())
                i += 1
            kind = "tip"
            if q_lines and q_lines[0].startswith("[!IMPORTANT]"):
                kind = "important"
                q_lines[0] = q_lines[0].replace("[!IMPORTANT]", "").strip()
            elif q_lines and q_lines[0].startswith("[!TIP]"):
                q_lines[0] = q_lines[0].replace("[!TIP]", "").strip()
            body = " ".join(x for x in q_lines if x)
            out.append(f'<div class="callout {kind}">{inline_md(body)}</div>')
            continue
        if ln.startswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].startswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            headers = [c.strip() for c in tbl_lines[0].strip("|").split("|")]
            out.append('<div class="table-wrap"><table><thead><tr>' + "".join(f"<th>{inline_md(h)}</th>" for h in headers) + "</tr></thead><tbody>")
            for rln in tbl_lines[2:]:
                cells = [c.strip() for c in rln.strip("|").split("|")]
                out.append("<tr>" + "".join(f"<td>{inline_md(c)}</td>" for c in cells) + "</tr>")
            out.append("</tbody></table></div>")
            continue
        if re.match(r"^\d+\.\s+", ln) or ln.startswith("- "):
            is_ol = bool(re.match(r"^\d+\.\s+", ln))
            tag = "ol" if is_ol else "ul"
            out.append(f"<{tag}>")
            while i < len(lines) and (re.match(r"^\d+\.\s+", lines[i]) or lines[i].startswith("- ") or lines[i].startswith("   ")):
                raw = re.sub(r"^(\d+\.\s+|-\s+)", "", lines[i].strip())
                parts = [raw]
                i += 1
                while i < len(lines) and lines[i].startswith("   ") and not re.match(r"^\d+\.\s+", lines[i]):
                    sub = lines[i].strip()
                    if sub.startswith("- "):
                        parts.append("<br>&bull; " + sub[2:])
                    else:
                        parts.append(" " + sub)
                    i += 1
                out.append(f"<li>{inline_md(''.join(parts))}</li>")
            out.append(f"</{tag}>")
            continue
        out.append(f"<p>{inline_md(ln.strip())}</p>")
        i += 1
    return "\n".join(out)


def main() -> None:
    if HUB_DIR.exists():
        shutil.rmtree(HUB_DIR)
    (HUB_DIR / "assets").mkdir(parents=True, exist_ok=True)
    for f in ASSETS_SRC.iterdir():
        shutil.copy2(f, HUB_DIR / "assets" / f.name)

    body_html = md_to_html(MD_PATH.read_text(encoding="utf-8"))
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sequential Sim Shifter v6.3 — Illustrated Assembly Manual</title>
<style>
  :root {{
    --bg: #0b1120; --panel: #111827; --border: #1f2937; --text: #e5e7eb;
    --muted: #9ca3af; --accent: #38bdf8; --accent2: #f97316;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--bg); color: var(--text); font: 15.5px/1.62 system-ui, -apple-system, sans-serif; }}
  .topbar {{
    position: sticky; top: 0; z-index: 20; background: rgba(11,17,32,0.92); backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--border); padding: 12px 24px; display: flex; flex-wrap: wrap; gap: 14px; align-items: center; justify-content: space-between;
  }}
  .topbar strong {{ color: #f8fafc; font-size: 15px; }}
  .navlinks a {{
    color: var(--accent); text-decoration: none; font-weight: 600; font-size: 13.5px;
    padding: 6px 12px; border: 1px solid rgba(56,189,248,0.32); border-radius: 999px; margin-left: 6px;
  }}
  .navlinks a:hover {{ background: rgba(56,189,248,0.12); }}
  main {{ max-width: 980px; margin: 0 auto; padding: 28px 22px 72px; }}
  h1 {{ font-size: 28px; line-height: 1.25; color: #f8fafc; margin: 6px 0 14px; }}
  h2 {{ font-size: 21px; color: #f8fafc; margin: 34px 0 12px; padding-bottom: 6px; border-bottom: 1px solid var(--border); }}
  h3 {{ font-size: 17.5px; color: var(--accent); margin: 28px 0 10px; }}
  code {{ background: #1e293b; color: #7dd3fc; padding: 2px 6px; border-radius: 5px; font-size: 0.9em; }}
  a {{ color: var(--accent); }}
  hr {{ border: 0; border-top: 1px solid var(--border); margin: 30px 0; }}
  .callout {{
    padding: 14px 18px; border-radius: 10px; margin: 16px 0; background: #132038; border-left: 4px solid var(--accent);
  }}
  .callout.important {{ background: #261a14; border-left-color: var(--accent2); }}
  .table-wrap {{ overflow-x: auto; margin: 14px 0 20px; border: 1px solid var(--border); border-radius: 10px; }}
  table {{ width: 100%; border-collapse: collapse; background: var(--panel); font-size: 14px; }}
  th, td {{ padding: 10px 13px; text-align: left; border-bottom: 1px solid var(--border); vertical-align: top; }}
  th {{ background: #172135; color: #f1f5f9; font-weight: 600; }}
  li {{ margin: 7px 0; }}
  .media-card {{
    margin: 18px 0 22px; background: var(--panel); border: 1px solid var(--border);
    border-radius: 12px; overflow: hidden; box-shadow: 0 12px 28px rgba(0,0,0,0.35);
  }}
  .media-card img {{ display: block; width: 100%; height: auto; }}
  .media-card figcaption {{
    padding: 10px 14px; font-size: 13px; color: var(--muted); border-top: 1px solid var(--border);
    display: flex; align-items: center; gap: 10px;
  }}
  .pill {{
    background: rgba(56,189,248,0.16); color: var(--accent); font-weight: 700; font-size: 11px;
    padding: 2px 8px; border-radius: 999px; letter-spacing: 0.04em;
  }}
</style>
</head>
<body>
<div class="topbar">
  <strong>Sequential Sim Shifter v6.3 &middot; Step-by-Step Assembly Manual</strong>
  <div class="navlinks">
    <a href="/shifter-sim/">3D WebGL Simulator &rarr;</a>
    <a href="/shifter-bom/">Ordered McMaster BOM &rarr;</a>
    <a href="/shifter-v6-spec/">v6 Spec &amp; Boolean Proof &rarr;</a>
  </div>
</div>
<main>
{body_html}
</main>
</body>
</html>
"""
    (HUB_DIR / "index.html").write_text(page, encoding="utf-8")
    print(f"Wrote {HUB_DIR / 'index.html'} + {len(list((HUB_DIR / 'assets').iterdir()))} media assets!")


if __name__ == "__main__":
    main()
