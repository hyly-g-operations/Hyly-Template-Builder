---
name: hyly-template-builder
description: >
  End-to-end Hyly email template generation from a design PDF. Automatically
  extracts brand colors, detects layout sections, writes a validated build script,
  and delivers production-ready JSON + HTML preview. Use when anyone says:
  "build a template", "create a hyly template", "generate template from PDF",
  "/hyly-template-builder", "build this design", "create template for [property]",
  "make an eblast template", "make a newsletter template", "convert this PDF to a template",
  "build from design", "generate JSON template", "hyly template from design file".
  Also trigger when a PDF is uploaded with clear email design intent.
license: Apache 2.0
---

# Hyly Template Builder

## Overview

Converts a property design PDF into a production-ready Hyly platform template
(JSON + HTML preview + Python build script) with zero manual HTML writing.
Uses PyMuPDF + Pillow + NumPy for pixel-accurate color extraction, then follows
the clone-and-patch methodology via `hyly_agent_v8.py` to assemble validated
hylets. Target: **0 CRIT errors** from the 26-check validator before any handoff.

Reads `hyly_agent_v8.py`, `Master_Template`, `HOW_TO_BUILD_A_TEMPLATE_v5.md`,
and `hyly_implementation_checklist_v4_0.html` from Project Knowledge automatically.

---

## Quick Reference

| Term | Description |
|---|---|
| `hylet` | A single content slice in a Hyly template (header, splash, BFS, etc.) |
| `el_id` | Unique ID identifying a slice type in the master template |
| `clone()` | Deep-copies a hylet from master — always the starting point |
| `normalise_static_slice()` | Strips hyly-* attrs from Header/Address/Footer/Website Links text1 |
| `assemble_nl_text1()` | Stitches all slice text1s into the NewsletterHylet shell |
| `hyblast` | JSON pool declaring which fields are campaign-editable |
| `STYLE3_DESIGN` | `{"edit_time":"design","slice_repeat":"+1"}` — locks design slices |
| `build_bfs_section()` | Agent builder for Background Full Section content |
| `build_splash_html()` | Agent builder for full-bleed image slices |
| `save_and_report()` | Writes JSON + HTML, runs all 26 validator checks |
| Path A | Clone from master + surgical patch (preferred for standard slices) |
| Path B | Agent builder functions (for custom/heavily modified sections) |
| `#F4EFE6` example | Always pixel-sample — never eyeball brand colors |
| `src="#"` | All image CDN paths replaced with `#` — client uploads later |

---

## Prerequisites

The following must be in **Project Knowledge** before this skill runs:

- `hyly_agent_v8.py` — core engine (clone, build, validate, save functions)
- `Master_Template__04_28_1433` (or latest) — canonical clone source
- `HOW_TO_BUILD_A_TEMPLATE_v5.md` — build rules and methodology
- `hyly_implementation_checklist_v4_0.html` — 26-check validation reference

Required Python libraries (auto-installed if missing):
```
PyMuPDF (fitz)    — PDF rendering
Pillow (PIL)      — image I/O + pixel sampling
NumPy             — vectorized color math
```

---

## Core Workflow

### Step 1 — Render PDF at High Resolution

```python
import fitz
doc = fitz.open("design.pdf")
pix = doc[0].get_pixmap(matrix=fitz.Matrix(4, 4))  # 288 DPI
pix.save("/home/claude/design_render.png")
```

Render at **4× zoom minimum**. Lower resolution causes color sampling errors.
Note rendered pixel dimensions — all coordinate sampling scales by 4×.

---

### Step 2 — Pixel-Sample Brand Colors

Scan a vertical center-column strip to map section boundaries:
```python
for y in range(0, height, 200):
    px = img.getpixel((width//2, y))
    # Identify: header bg, splash image zone, BFS bg, footer bg
```

Then sample specific zones for each color token:
```python
# Background color — sample header area (always cream/white/dark)
bg_color = img.getpixel((centerX, headerY))

# Text color — scan for darkest pixels in title/body zone
for y in range(bfsStartY, bfsEndY, 15):
    for x in range(leftEdge, rightEdge, 5):
        px = img.getpixel((x, y))
        brightness = sum(px) / 3
        if brightness < 150:
            text_color = px  # darkest = text
```

Output 2–4 hex color constants:
```python
BG   = '#F4EFE6'   # background (all section bgs)
TEXT = '#56483B'   # all text, logo, dividers
# Add CTA_BG, ACCENT etc. only if design has them
```

---

### Step 3 — Detect Layout Sections

Read the design top-to-bottom and identify sections:

| Section | Master el_id | Hyblast |
|---|---|---|
| Outlook Hack Top | `1469551839379762925` | None |
| NewsletterHylet | `1435946305177981433` | None |
| Header | `EL_HEADER` | `hyblast_header()` → None |
| Splash | `EL_SPLASH` | `hyblast_content_slice()` |
| Background Full Section | `EL_BFS` | `hyblast_content_slice()` |
| Left + Right Images | `EL_LEFT_RIGHT_IMAGES` | `hyblast_content_slice()` |
| Website Links | `EL_WEBSITE_LINKS` | `hyblast_website_links()` |
| Address | `EL_ADDRESS` | `hyblast_address()` → None |
| Footer | `EL_FOOTER` | `hyblast_footer()` → None |
| Outlook Hack Bottom | `1518629348319962805` | None |

---

### Step 4 — Write Build Script

Copy `hyly_agent_v8.py` from project knowledge to `/home/claude/`.
Copy master template JSON to `/home/claude/`.

Write `build_[property_name].py` following this structure:

```python
# 1. Import agent functions
from hyly_agent_v8 import clone, normalise_static_slice, ...

# 2. Define brand constants
BG   = '#XXXXXX'
TEXT = '#XXXXXX'

# 3. Build each slice:
#    clone() → replace text1 → set hyblast + style3 + position

# 4. Static slices (Header, Address, Footer, Website Links):
#    clone() → fresh Stella-specific text1 → normalise_static_slice()
#    Header/Address/Footer: also set hyblast = None

# 5. Assemble NL text1:
#    h_nl['text1'] = assemble_nl_text1(nl_master['text1'], [all slice text1s])
#    h_nl['style3'] = None  ← CRIT requirement

# 6. Output dict:
#    output = {**master_top_level_fields, 'hylets': [all hylets]}

# 7. Save + validate:
#    save_and_report(output, NAME, OUT_DIR)
```

---

### Step 5 — Execute and Validate

```bash
python3 build_[property_name].py
```

Expected output:
```
✓ All checks passed
📦 JSON: XXkB   HTML: XXkB   Hylets: N   Time: 0.0s
```

**If CRIT errors appear:**
1. Read the error message carefully
2. Identify which hylet/field is failing
3. Fix only the failing check — do not regenerate the whole script
4. Re-run until 0 CRIT
5. Max 3 fix iterations — if still failing, report the specific error

---

### Step 6 — Deliver Outputs

Present three files:
- `[Property]_[Type].json` — platform import file
- `[Property]_[Type].html` — browser preview
- `build_[property].py` — repeatable build script

Report build summary:
```
✓ 26/26 checks · 0 CRIT
Brand: BG=#XXXXXX  TEXT=#XXXXXX
Sections: Header → Splash → BFS → Grid → Footer
Hylets: N   Build time: 0.0s   LLM tokens: 0
```

---

## Key Patterns & Examples

### Pattern 1 — Standard E-Blast (Stella example)

**Input:** `Stella_E-Blast_V1.pdf`
**Colors sampled:** `BG=#F4EFE6`, `TEXT=#56483B`
**Sections detected:** Header, Splash, BFS (title+body+CTA link), 2-col grid, Footer

```python
# Splash — full-bleed, design-locked
h_splash = clone(EL_SPLASH, MASTER)
h_splash['text1'] = build_splash_html(
    img_src='#', link_url='#', width=600,
    edit_id='splash_image_large', label='Splash Image'
)
h_splash['style3'] = STYLE3_DESIGN

# BFS — cream bg, centred text, text-link CTA (not button)
bfs_rows = (
    build_text_row('LOREM IPSUM DOLOR', 'splash_title', 'Title',
                   TEXT, FONT_SEMI, '20px', '26px', '4px 0 20px 0',
                   extra_style=' letter-spacing:5px; text-transform:uppercase;') +
    build_text_row('Body copy...', 'full_body_text', 'Body',
                   TEXT, FONT_REG, '13px', '20px', '0 20px 28px 20px',
                   is_html=True) +
    cta_link_row  # <a> with underline, NOT build_cta_button_html()
)
h_bfs['text1'] = build_bfs_section(BG, '44px 40px 0 40px', bfs_rows)
```

### Pattern 2 — Static Footer Section

```python
# Clone → fresh property-specific HTML → normalise → clear hyblast
h_footer = clone(EL_FOOTER, MASTER)
h_footer['text1'] = """
<tr>
  <td bgcolor="#F4EFE6" style="background-color:#F4EFE6; padding:0;">
    ... VIEW IN BROWSER | LEGAL | UNSUBSCRIBE ...
  </td>
</tr>
"""
normalise_static_slice(h_footer)  # strips any hyly-* attrs
h_footer['hyblast'] = None        # static — not campaign-editable
h_footer['position'] = 8
```

---

## Common Pitfalls

**Writing HTML from scratch instead of cloning**
Always start with `clone(el_id, MASTER)` to get structural fields
(el_id, position, hyblast schema, style3). Replace only `text1`.

**Forgetting `h_nl['style3'] = None`**
This is a hard CRIT. Set it explicitly after cloning the NL hylet.
`assemble_nl_text1()` does NOT set it for you.

**Eyeballing colors instead of pixel-sampling**
`#56483B` looks like "dark brown" to the eye but may be `#4A3B2E` or
`#5C4A3D`. Always use PyMuPDF + Pillow. Never guess.

**Omitting Outlook hack top/bottom from `slice_text1s`**
Both must be the **first and last entries** in the list passed to
`assemble_nl_text1()`. Missing either causes CRIT 8 or CRIT 9.

**Using `link_url_enabled` with key name `cta_btn` in hyblast**
CRIT 25 fires if both `"cta_btn"` and `"link_url_enabled"` appear in the
same hyblast string. Use `btn_url_enabled`/`btn_text_enabled` for buttons,
or rename key to `cta_link` for text links.

**Not nulling hyblast on Header/Address/Footer**
These static slices must have `hyblast = None`. `normalise_static_slice()`
strips text1 attrs but does NOT clear hyblast — set it explicitly.

**Leaving CDN image URLs in text1**
All `src="https://cdn-media.hy.ly/..."` must become `src="#"`.
Use: `re.sub(r'src="https://cdn-media\.hy\.ly/[^"]*"', 'src="#"', html)`

---

## Critical Rules

**Rule 1 — Clone-and-patch only**
Never write slice `text1` HTML from scratch using raw strings.
Always `clone(el_id, MASTER)` first, then replace or patch `text1`
using agent builder functions (`build_bfs_section()`, `build_splash_html()`, etc.).

**Rule 2 — 0 CRIT before handoff**
`save_and_report()` runs 26 checks. Do not deliver any template with CRIT
errors. Fix and re-run until all 26 pass. One WARN for black text on gold CTA
button is an accepted false positive — all others must resolve.

**Rule 3 — Pixel-sample, never eyeball**
Brand colors must be extracted via PyMuPDF + Pillow + NumPy at 4× zoom.
Never approximate from visual inspection or PDF metadata.

**Rule 4 — All images use `src="#"`**
Every image placeholder must be `src="#"`. Regex-scrub any CDN URLs that
survive from the master clone. Client uploads real assets after template import.

**Rule 5 — NL style3 must be null**
`h_nl['style3'] = None` is mandatory. The validator CRIT-fails if any
non-null value is present on the NewsletterHylet style3 field.

**Rule 6 — assemble_nl_text1 receives hack top as first, hack bottom as last**
The Outlook hack top/bottom live inside `<center id="container">` and are
injected as the first and last entries in `slice_text1s`. Omitting either
breaks the email in Outlook and fails CRIT checks 8 and 9.
