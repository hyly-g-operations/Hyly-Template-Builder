# Hyly Email Template — Build Guide  v5
**Agent:** `hyly_agent_v8.py` v8.4.0 · **Master:** `Master_Template__04_28_1433`

---

## The Two Build Paths

### Path A — Master Slice Build
Use when sections match master slice types (Splash, BFS, Left+Right Images, etc.)
```
clone(el_id) → patch text1 → hyblast_from_master() → normalise_static_slice() (static only)
```

### Path B — Custom Slice Build
Use when the design has sections not in master (e.g. branded hero, residences card, custom CTA shell)
```
build_splash_html() / build_bfs_section() + build_text_row() / build_cta_button_html()
→ make_custom_hylet(new_el_id, label, pos, text1)
→ hyblast = None  (design-only) or hyblast_content_slice() (campaign-editable)
```

---

## Non-Negotiable Rules

| Rule | Detail |
|---|---|
| **Clone-and-patch for master slices** | `clone(el_id)` → regex patches only. Never rewrite text1 HTML from scratch for master slices. |
| **Custom slices may be written from scratch** | Use `build_splash_html()`, `build_bfs_section()`, `build_text_row()`, `build_cta_button_html()` |
| **hyblast from master for master slices** | `hyblast_from_master(el_id)` always. Never hand-build for master slices. |
| **hyblast=None is valid for custom design-only slices** | Real production templates (Custom_Template_2/3) confirm this. Only set hyblast if the slice needs campaign editing. |
| **normalise_static_slice() on Header/Address/Footer/Website Links** | Strips hyly-* from text1. Does NOT clear hyblast. |
| **NL style3 = None** | Hard CRIT. Set after `assemble_nl_text1()`. |
| **0 CRIT before handoff** | `save_and_report()` must show 0 CRIT. |

---

## Complete Hylet Sequence

```
pos=1           Outlook Hack Top      (clone — never modify)
pos=2           NewsletterHylet       (clone shell — text1 rebuilt via assemble_nl_text1)
pos=2           Header                (clone + patch logo + normalise_static_slice)
pos=3           Hero/Splash           (master clone OR custom via build_splash_html)
pos=4..N        Content sections      (master clones or custom via builders)
pos=last-2      Address               (clone + patch content + normalise_static_slice)
pos=last-1      Footer                (clone + patch + normalise_static_slice)
pos=1654609492  Outlook Hack Bottom   (clone — never modify)
```

---

## Hyblast Rules by Slice Type

| Slice Type | hyblast | Pool keys / Schema |
|---|---|---|
| Master content slices (Splash, BFS, CTA, etc.) | `hyblast_from_master(el_id)` | 10-slot CONTENT_HYBLAST_POOL |
| Custom design-only slices | `None` | — |
| Custom campaign-editable slices | `hyblast_content_slice()` | 10-slot pool |
| Header | `hyblast_from_master(EL_HEADER)` | `{header_logo: ...}` |
| Address | `hyblast_from_master(EL_ADDRESS)` | `{property_name, property_address, property_phone, property_email}` |
| Footer | `hyblast_from_master(EL_FOOTER)` | `{company_logo: ...}` |
| Website Links | `hyblast_from_master(EL_WEBSITE_LINKS)` | 5 link slots |
| **NEVER** | `{"type":..., "value":...}` | Old schema — validator CRIT |
| **NEVER** | `cta_btn` with `link_url_enabled` | Use `btn_url_enabled` — validator CRIT |

---

## Custom Slice Builders

### build_splash_html()
```python
text1 = build_splash_html(
    img_src   = '#',                    # CDN URL or placeholder
    link_url  = SITE_URL,
    alt       = 'Hero Image',
    width     = 600,
    edit_id   = 'hero-image',           # meaningful name, not generic 'splash_image'
    label     = 'Hero Image',
    dimension = '600xauto',
    bg        = '#000000',              # optional outer bg color
)
```

### build_bfs_section() + row builders
```python
rows = ''
rows += build_text_row(
    'Home of the week', 'pretitle', 'Pretitle',
    color='#f2f0e3', font='Helvetica, Arial, sans-serif',
    font_size='20px', line_height='24px', padding='0 0 50px 0',
    extra_style='text-transform:uppercase;', css_class='headline'
)
rows += build_text_row(
    'YOUR<br>STUDIO<br>AWAITS', 'title2', 'Title',
    color='#f2f0e3', font="'Arial Narrow', Arial, sans-serif",
    font_size='106px', line_height='94px', padding='0 0 50px 0',
    extra_style='text-transform:uppercase;', css_class='title'
)
rows += build_cta_button_html(
    SITE_URL, 'Schedule a visit',
    bg_color='#f2f0e3', text_color='#000000',
    font='Helvetica, Arial, sans-serif',
    border_radius='50px',              # pill button
    edit_id='cta2'
)
text1 = build_bfs_section('#000000', '50px 30px', rows, 'YOUR STUDIO AWAITS')
```

### make_custom_hylet()
```python
h = make_custom_hylet(
    el_id    = 1865856692340586933,    # from source template or generate new
    label    = 'Hero',
    position = 3,
    text1    = text1,
    style3   = STYLE3_DESIGN,          # '{"edit_time":"design","slice_repeat":"+1"}'
    hyblast  = None                    # or hyblast_content_slice() if campaign-editable
)
```

---

## style3 Reference

| Value | When to use |
|---|---|
| `STYLE3_CLONE = '{"edit_time":"clone"}'` | Outlook Hack Top/Bottom |
| `STYLE3_CLONE_REPEAT = '{"edit_time":"clone","slice_repeat":"+1"}'` | Header, Address, Footer, Website Links |
| `STYLE3_DESIGN = '{"edit_time":"design","slice_repeat":"+1"}'` | ALL content slices (master + custom) |
| `None` | NewsletterHylet only (validator CRIT if not None) |

---

## Patterns From Real Templates

### Community Update (continental_residences)
- Header: **thin colored bar** (no logo) — 6px height, brand color bg
- Content: dark bg (`#224C55`) with title + body on the same bg
- Address: **fully custom HTML** with logo image, phone, website, social icons, fair housing
- Footer: **fully custom HTML** with legal copy, social icons, management company
- Multiple `hyly-edit` per slice (e.g. `Title-Text-1`, `Subtitle-Text-clone-1`)
- `hyblast` uses simple single-key pool (`{title: ...}`, `{body: ...}`, `{splash_image: ...}`)

### Custom_Template_2/3 (west_side_square)
- Header: **black bg** with wide logo (width=500)
- Custom `el_id` slices (1865856692340586933, 1865856731589758664) — **hyblast=None**
- BFS section: **giant title** (106px), pretitle, subtitle, dual body text, pill CTA
- `hyly-edit` names are semantic: `pretitle`, `body-text1`, `body-text2`, `residences-logo`
- Address: uses `{%suborg.*%}` macros directly (phone, email, address)
- Footer: Greystar housing icons + Unsubscribe only
- Hack Bottom at pos=1779419646 (not the standard 1654609492) — both are valid

---

## Validator 26-Check Summary

| # | Level | Check |
|---|---|---|
| 1-3 | CRIT | Header/Address/Footer text1 = 0 hyly-edit attrs |
| 4 | CRIT | No hyly-edit= in NL text1 |
| 5-9 | CRIT | NL has leftmargin, container, DOCTYPE, hack top/bottom |
| 10-12 | CRIT | NL has text2, text3, style1 |
| 13 | CRIT | NL style3 = null |
| 14-15 | CRIT | NL and Header at position=2 |
| 16 | CRIT | Outlook Hack Bottom present |
| 17-20 | WARN | bgcolor, no VML, no background= on td, font present |
| 21 | INFO | line-height:24PX (CTA button) |
| 22 | CRIT | ≥3 hylets |
| 23 | CRIT | All hylets non-empty label |
| 24 | CRIT | No old {type/value} hyblast schema |
| 25 | CRIT | cta_btn uses btn_url_enabled (not link_url_enabled) |
| 26 | WARN | CTA not color:black |

---

## Build Script Template

```python
#!/usr/bin/env python3
import sys, json, re, copy, time
sys.path.insert(0, '/path/to/agent')
from hyly_agent_v8 import (
    clone, hyblast_from_master, make_custom_hylet,
    normalise_static_slice, assemble_nl_text1, save_and_report,
    build_splash_html, build_bfs_section, build_text_row,
    build_image_row, build_cta_button_html,
    EL_OUTLOOK_HACK_TOP, EL_NEWSLETTER, EL_HEADER,
    EL_SPLASH, EL_BFS, EL_LEFT_RIGHT_IMAGES,
    EL_WEBSITE_LINKS, EL_ADDRESS, EL_FOOTER,
    EL_OUTLOOK_HACK_BOTTOM,
    STYLE3_DESIGN, STYLE3_CLONE_REPEAT,
    hyblast_from_master, hyblast_content_slice,
)

t0 = time.time()
MASTER_PATH = 'path/to/Master_Template__04_28_1433.json'
OUT_DIR = '/mnt/user-data/outputs/'
SITE_URL = 'https://property.com/?utm_medium=email&utm_source=hyly...'

# ── Framework ─────────────────────────────────────────────────────────────
h_hack_top   = clone(EL_OUTLOOK_HACK_TOP,    MASTER_PATH); h_hack_top['position']   = 1
h_nl         = clone(EL_NEWSLETTER,           MASTER_PATH); h_nl['position']         = 2; h_nl['title1'] = SUBJECT
h_hack_bot   = clone(EL_OUTLOOK_HACK_BOTTOM,  MASTER_PATH); h_hack_bot['position']   = 1654609492

# ── Header (Path A: master clone) ─────────────────────────────────────────
h_header = clone(EL_HEADER, MASTER_PATH); h_header['position'] = 2
t1 = h_header['text1']
# patch: logo src, href, bg color
h_header['text1']   = t1
h_header['hyblast'] = hyblast_from_master(EL_HEADER, MASTER_PATH)
h_header            = normalise_static_slice(h_header)

# ── Hero splash (Path B: custom) ──────────────────────────────────────────
hero_html = build_splash_html('#', SITE_URL, edit_id='hero-image', bg='#000000')
h_hero = make_custom_hylet(1865856692340586933, 'Hero', 3, hero_html)

# ── Content (Path B: custom BFS) ──────────────────────────────────────────
rows = ''
rows += build_text_row('HEADLINE', 'pretitle', 'Pretitle',
    '#ffffff', 'Helvetica, Arial', '20px', '24px', '0 0 30px 0',
    extra_style='text-transform:uppercase;')
rows += build_cta_button_html(SITE_URL, 'LEARN MORE', '#ffffff', '#000000',
    'Helvetica, Arial', border_radius='50px')
bfs_html = build_bfs_section('#000000', '50px 30px', rows, 'Featured Section')
h_bfs = make_custom_hylet(EL_BFS, 'Featured Section', 4, bfs_html, hyblast=None)

# ── Address (Path A: master clone) ────────────────────────────────────────
h_address = clone(EL_ADDRESS, MASTER_PATH); h_address['position'] = 8
t1 = h_address['text1']
# patch: content text
h_address['text1']   = t1
h_address['hyblast'] = hyblast_from_master(EL_ADDRESS, MASTER_PATH)
h_address            = normalise_static_slice(h_address)

# ── Footer (Path A: master clone) ─────────────────────────────────────────
h_footer = clone(EL_FOOTER, MASTER_PATH); h_footer['position'] = 9
t1 = h_footer['text1']
# patch: logo src, etc.
h_footer['text1']   = t1
h_footer['hyblast'] = hyblast_from_master(EL_FOOTER, MASTER_PATH)
h_footer            = normalise_static_slice(h_footer)

# ── Assemble ──────────────────────────────────────────────────────────────
all_hylets = [h_hack_top, h_nl, h_header, h_hero, h_bfs, h_address, h_footer, h_hack_bot]
non_nl     = [h.get('text1') or '' for h in all_hylets if h['type'] != 'Mktg::NewsletterHylet']
h_nl['text1']  = assemble_nl_text1(h_nl['text1'], non_nl)
h_nl['style3'] = None  # CRIT

with open(MASTER_PATH) as f:
    master = json.load(f)
output = {k: v for k, v in master.items() if k != 'hylets'}
output['subject']  = SUBJECT
output['hylets']   = all_hylets

save_and_report(output, name='property_slug', out_dir=OUT_DIR, t0=t0)
```
