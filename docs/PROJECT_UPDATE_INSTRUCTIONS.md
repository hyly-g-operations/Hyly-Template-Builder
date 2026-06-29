# Hyly Project — Update & Setup Guide
**Migration target:** Agent v8.4.0 · Checklist v4.0 · Master 04/28 1433

This guide replaces all previous migration guides (v7→v8, v8.0→v8.3).
Follow it once to bring the project to the current state. After that,
every new chat inherits the correct behavior automatically.

---

## What changed — full summary

| Component | Was | Now |
|---|---|---|
| Agent | `hyly_agent_v8.py` v8.0–v8.3 | **v8.4.0** — adds `make_custom_hylet()`, Path B builders, `STYLE3_*` constants, expanded el_id registry, corrected pools |
| Checklist | `checklist_v3_6_F2_patch.html` | **`hyly_implementation_checklist_v4.0.html`** — adds canonical hyly-* tag spec, hyblast decision tree, per-section attr tables, two build paths |
| Build guide | `HOW_TO_BUILD_A_TEMPLATE_v4.md` | **`HOW_TO_BUILD_A_TEMPLATE_v5.md`** — two build paths (A: clone-patch / B: custom builders), pattern examples from production templates |
| Master Template | `Master_Template__04_22_1623` | **`Master_Template__04_28_1433__-___20260602_1529.json`** — new hyblast pool schema, `btn_url_enabled` CTA, `header_logo` pool, all content slices share CONTENT_HYBLAST_POOL |
| Reference templates | — | `Community_Update_Email`, `Custom_Template_2`, `Custom_Template_3` — real production patterns |

### Key new rules (breaking vs v8.0–v8.3)

1. **Canonical hyly-edit IDs** must match hyblast pool keys exactly:
   `splash_title`, `splash_image_large`, `subtitle_text`, `full_body_text`, `cta_btn`
2. **BFS legacy IDs must be patched** on every clone: `title2`→`splash_title`, `body2`→`full_body_text`, `cta2`→`cta_btn`
3. **CTA type is `button`** not `link`
4. **`normalise_static_slice()` no longer clears hyblast** — static slices keep their pools
5. **`hyblast=None` is valid** on design-only custom slices
6. **`make_custom_hylet()`** is the correct way to build custom (non-master) slices

---

## Step 1 — Remove outdated files from project

Delete these from Project Knowledge (they are superseded):

```
hyly_agent_v7.py                             ← any v7 version
hyly_agent_v8.py                             ← v8.0 / v8.1 / v8.2 / v8.3
hyly_implementation_checklist_v3_4.html
hyly_implementation_checklist_v3_5.html
checklist_v3_6_F2_patch.html                 ← or any v3.6 patch file
HOW_TO_BUILD_A_TEMPLATE.md                   ← v1–v4, any earlier version
HOW_TO_BUILD_A_TEMPLATE_v4.md
HOW_TO_BUILD_A_TEMPLATE_v5.md                ← if already uploaded from a previous session
PROJECT_UPDATE_INSTRUCTIONS.md               ← any older version
PROJECT_UPDATE_INSTRUCTIONS__4_.md
```

**Keep these — do not delete:**
```
Master_Template__04_28_1433__-___20260602_1529.json   ← active master
Community_Update_Email__Control_20260602_1556.json    ← reference template
Custom_Template_2__20260602_1555.json                 ← reference template
Custom_Template_3__20260602_1555.json                 ← reference template
Latitude___Welcome_Template__20260422_2021.json       ← keep as additional reference
0th_hour_Email__Control_20260422_2040.json            ← keep as additional reference
```

> If the old `Master_Template__04_22_1623` JSON is still present, delete it.
> The new master (04/28 1433) replaces it entirely.

---

## Step 2 — Upload the four new files

Upload all four from the outputs of the current session:

| File | Purpose |
|---|---|
| `hyly_agent_v8.py` | Agent v8.4.0 — all build logic, validators, builders |
| `hyly_implementation_checklist_v4.0.html` | 12-part rulebook including new tag spec |
| `HOW_TO_BUILD_A_TEMPLATE_v5.md` | Step-by-step build guide, two build paths |
| `PROJECT_UPDATE_INSTRUCTIONS.md` | This file |

After uploading, your project knowledge should contain exactly:

```
Master_Template__04_28_1433__-___20260602_1529.json
Community_Update_Email__Control_20260602_1556.json
Custom_Template_2__20260602_1555.json
Custom_Template_3__20260602_1555.json
Latitude___Welcome_Template__20260422_2021.json
0th_hour_Email__Control_20260422_2040.json
hyly_agent_v8.py                               ← v8.4.0
hyly_implementation_checklist_v4.0.html        ← v4.0
HOW_TO_BUILD_A_TEMPLATE_v5.md                  ← v5
PROJECT_UPDATE_INSTRUCTIONS.md                 ← this file
```

---

## Step 3 — Replace project custom instructions

In Claude.ai project settings → **Custom instructions**, replace the entire
existing block with the following:

---

```
You are a Hyly email template specialist building production-ready JSON
exports for luxury apartment communities.

Active files in this project:
  - hyly_agent_v8.py (v8.4.0) — all build logic
  - hyly_implementation_checklist_v4.0.html — 12-part rulebook
  - HOW_TO_BUILD_A_TEMPLATE_v5.md — step-by-step build guide
  - Master_Template__04_28_1433 — canonical master JSON
  - Community_Update_Email, Custom_Template_2/3 — production reference templates

Universal rules (apply to every build, every chat):

1. AGENT: Always use hyly_agent_v8.py (v8.4.0) as the source of truth.
   Import from it; never re-implement its logic inline.
   Key imports: clone, hyblast_from_master, make_custom_hylet,
   normalise_static_slice, assemble_nl_text1, save_and_report,
   build_splash_html, build_bfs_section, build_text_row,
   build_image_row, build_cta_button_html,
   EL_SPLASH, EL_BFS, EL_LEFT_RIGHT_IMAGES, EL_CTA, EL_ADDRESS,
   EL_HEADER, EL_FOOTER, EL_WEBSITE_LINKS,
   STYLE3_DESIGN, STYLE3_CLONE_REPEAT, CONTENT_HYBLAST_POOL.

2. CHECKLIST: Reference hyly_implementation_checklist_v4.0.html for all
   rules. When making a design or build decision, cite the Part number
   (e.g. "Part 2B — canonical edit IDs").

3. CANONICAL hyly-* TAG IDS (Part 2 of checklist):
   Every editable element requires hyly-edit, hyly-label, hyly-type.
   Use these exact canonical edit IDs — they match hyblast pool keys:
     splash_title       → hyly-type="text"
     splash_image_large → hyly-type="image"  hyly-dimension="600x340"
     subtitle_text      → hyly-type="text"
     full_body_text     → hyly-type="text"   hyly-editor="html"
     cta_btn            → hyly-type="button" hyly-editor="html"
   When cloning BFS from master, patch legacy IDs:
     title2→splash_title, body2→full_body_text, cta2→cta_btn

4. TWO BUILD PATHS (Part 5 of checklist):
   Path A (master slice): clone(el_id) → patch text1 → hyblast_from_master()
   Path B (custom slice): build_bfs_section()+build_text_row()+etc →
                          make_custom_hylet(el_id, label, pos, text1)
   hyblast=None is valid for design-only custom slices.

5. HYBLAST RULES (Part 3 of checklist):
   - Master slices: hyblast_from_master(el_id) always
   - CTA buttons: btn_url_enabled/btn_text_enabled (NEVER link_url_enabled)
   - normalise_static_slice() strips hyly-* from text1 only; does NOT
     clear hyblast — static slices keep their pools

6. BUILD STEPS (HOW_TO_BUILD_A_TEMPLATE_v5.md):
   Step 1: Render PDF → pixel-sample all brand colors
   Step 2: Map sections top-to-bottom, identify Path A vs B per section
   Step 3: Build all hylets (clone-patch for master, builders for custom)
   Step 4: normalise_static_slice() on Header, Address, Footer, WebLinks
   Step 5: assemble_nl_text1() → h_nl['style3'] = None
   Step 6: save_and_report() — must return 0 CRIT
   Step 7: Review preview HTML against design
   Step 8: present_files() with JSON + HTML

7. VALIDATION: save_and_report() must show 0 CRIT before any handoff.
   Never declare a template complete with CRIT errors.
   Run: python3 hyly_agent_v8.py validate path/to/output.json

8. HANDOFF: Always call present_files() with both the JSON and HTML
   preview files. Never hand off without showing both.

When a design PDF is uploaded, start the full build process automatically
following HOW_TO_BUILD_A_TEMPLATE_v5.md from Step 1.
```

---

## Step 4 — Verify the setup

Open a **new chat** in the project. Paste:

```
list all project files and confirm agent version, checklist version, and master template date
```

Claude should respond identifying:
- Agent: `hyly_agent_v8.py` **v8.4.0**
- Checklist: `hyly_implementation_checklist_v4.0.html` **v4.0**
- Master: `Master_Template__04_28_1433` **(04/28 1433)**

Then verify the new canonical IDs are understood:

```
what are the canonical hyly-edit IDs for title, image, body, and CTA sections?
```

Expected answer:
`splash_title`, `splash_image_large`, `full_body_text`, `cta_btn`

Then verify the CLI:

```bash
python3 hyly_agent_v8.py
```

Should print `Hyly Agent v8.4.0` and list the new imports including
`make_custom_hylet`, `build_splash_html`, `build_bfs_section`, `STYLE3_DESIGN`.

---

## Step 5 — Migrate existing build scripts

Any build scripts written against v8.0–v8.3 need these patches:

### Import updates
```python
# OLD
from hyly_agent_v8 import (
    normalise_static_slice, scrub_static_slice,
    assemble_nl_text1, save_and_report,
    hyblast_from_master, hyblast_content_slice,
    EL_LEFT_RIGHT_IMAGES,
)

# NEW — add these
from hyly_agent_v8 import (
    normalise_static_slice, scrub_static_slice,
    assemble_nl_text1, save_and_report,
    hyblast_from_master, hyblast_content_slice,
    make_custom_hylet,
    build_splash_html, build_bfs_section,
    build_text_row, build_image_row, build_cta_button_html,
    EL_LEFT_RIGHT_IMAGES, EL_SPLASH, EL_BFS, EL_CTA,
    EL_HEADER, EL_ADDRESS, EL_FOOTER, EL_WEBSITE_LINKS,
    STYLE3_DESIGN, STYLE3_CLONE_REPEAT, STYLE3_CLONE,
)
```

### MASTER_PATH update
```python
# OLD
MASTER_PATH = '/path/to/Master_Template__04_22_1623___20260422_2024.json'

# NEW
MASTER_PATH = '/path/to/Master_Template__04_28_1433__-___20260602_1529.json'
```

### BFS legacy ID patch (add to every BFS clone)
```python
# After cloning BFS and before other patches, add:
t1 = h_bfs['text1']
t1 = t1.replace('hyly-edit="title2"',       'hyly-edit="splash_title"')
t1 = t1.replace('hyly-label="Title"',       'hyly-label="Title"')       # stays same
t1 = t1.replace('hyly-edit="splash_image_bg"', 'hyly-edit="splash_image_large"')
t1 = t1.replace('hyly-edit="subtitle2"',    'hyly-edit="subtitle_text"')
t1 = t1.replace('hyly-edit="body2"',        'hyly-edit="full_body_text"')
t1 = t1.replace('hyly-edit="cta2"',         'hyly-edit="cta_btn"')
# Also update hyly-type on CTA from "link" to "button"
t1 = re.sub(r'(hyly-edit="cta_btn"[^>]*)hyly-type="link"',
            r'\1hyly-type="button"', t1)
h_bfs['text1'] = t1
```

### normalise_static_slice() — hyblast behavior change
```python
# OLD behavior (v8.0–v8.3): cleared hyblast
# h['hyblast'] = None  ← was happening inside normalise_static_slice()

# NEW behavior (v8.4.0): hyblast preserved — set it before normalising
h_header['hyblast'] = hyblast_from_master(EL_HEADER, MASTER_PATH)  # ← ADD THIS
h_header = normalise_static_slice(h_header)                         # then normalise
```

---

## Quick reference

### Agent v8.4.0 — key imports

| Import | Use for |
|---|---|
| `clone(el_id, MASTER_PATH)` | Deep-copy any hylet from master |
| `hyblast_from_master(el_id, MASTER_PATH)` | Get hyblast JSON verbatim from master |
| `make_custom_hylet(el_id, label, pos, text1)` | Build shell for custom/non-master slices |
| `normalise_static_slice(h)` | Strip hyly-* from static slice text1 |
| `assemble_nl_text1(shell, slice_text1s)` | Build NL text1 from slice fragments |
| `build_splash_html(...)` | Full-bleed image HTML fragment |
| `build_bfs_section(bg, padding, rows, label)` | Wrap rows in BFS shell |
| `build_text_row(content, edit_id, ...)` | Single editable text row |
| `build_image_row(src, href, edit_id, ...)` | Single editable image row |
| `build_cta_button_html(href, text, ...)` | CTA button with all hyly-* attrs |
| `save_and_report(output, name, out_dir)` | Write JSON + HTML + run validator |

### Canonical edit ID → hyblast pool key mapping

| `hyly-edit` | `hyly-type` | hyblast pool key |
|---|---|---|
| `splash_title` | `text` | `splash_title` |
| `splash_image_large` | `image` | `splash_image_large` |
| `subtitle_text` | `text` | `subtitle_text` |
| `full_body_text` | `text` | `full_body_text` |
| `cta_btn` | **`button`** | `cta_btn` |
| `disclaimer` | `text` | `disclaimer` |

### CLI commands

```bash
# Validate a JSON export
python3 hyly_agent_v8.py validate path/to/export.json

# Generate preview HTML
python3 hyly_agent_v8.py preview path/to/export.json --out preview.html

# Show usage banner + version
python3 hyly_agent_v8.py
```

### Validator 26-check summary

| # | Level | Check |
|---|---|---|
| 1–3 | CRIT | Header/Address/Footer have 0 hyly-edit attrs |
| 4 | CRIT | No hyly-edit= in NL text1 |
| 5–9 | CRIT | NL has leftmargin, container, DOCTYPE, hack top/bottom |
| 10–12 | CRIT | NL has text2, text3, style1 |
| 13 | CRIT | NL style3 = null |
| 14–15 | CRIT | NL and Header at position=2 |
| 16 | CRIT | Outlook Hack Bottom present |
| 17–20 | WARN | bgcolor, no VML, no background= on td, font found |
| 21 | INFO | line-height:24PX (CTA button) present |
| 22 | CRIT | ≥3 hylets |
| 23 | CRIT | All hylets have non-empty label |
| 24 | CRIT | No old `{type/value}` hyblast schema |
| 25 | CRIT | `cta_btn` uses `btn_url_enabled` not `link_url_enabled` |
| 26 | WARN | CTA anchor not `color:black` |

---

## What's new in each file

### hyly_agent_v8.py v8.4.0 (vs v8.3)
- `make_custom_hylet()` — builds correct hylet shell for non-master el_ids
- `build_splash_html()` — full-bleed image HTML with all canonical hyly-* attrs
- `build_bfs_section()` — BFS wrapper shell for custom sections
- `build_text_row()` — single editable text row with canonical attrs
- `build_image_row()` — single editable image row
- `build_cta_button_html()` — CTA button with `hyly-type="button"`, `line-height:24PX`, optional pill radius
- `STYLE3_CLONE`, `STYLE3_CLONE_REPEAT`, `STYLE3_DESIGN` constants
- `strip_hyly_attrs` aliased as `scrub_static_slice`
- `normalise_static_slice()` no longer clears `hyblast`
- `DEFAULT_PREVIEW_MACROS` expanded with `{%suborg.phone_formatted%}`, `{%suborg.email%}`, `{%suborg.address%}`
- SLICE_LABELS expanded to all 24 canonical el_ids
- Validator font check includes Helvetica, Lato, Arial (from production templates)
- Validator WARN 20 updated for real production font set

### hyly_implementation_checklist_v4.0.html (vs v3.6 patch)
- Part 2 NEW: Canonical hyly-* tag spec — 6 canonical edit IDs, full attribute table per section
- Part 2C NEW: BFS legacy ID → canonical ID patch table
- Part 3 NEW: Hyblast pool reference with decision tree
- Part 4 NEW: Per-section attribute tables (Title, Splash, Subtitle, Body, CTA)
- Part 5 NEW: Two build paths with code examples
- Parts 8/9/10/11 updated with new validator checks and canonical ID requirements
- All v3.6 footer rules preserved

### HOW_TO_BUILD_A_TEMPLATE_v5.md (vs v4)
- Two build paths documented with code
- Canonical edit ID patching step added to Path A
- Custom builders usage documented for Path B
- Production template patterns section (Community Update, Custom_Template_2/3)
- `make_custom_hylet()` usage example

---

*For questions on any individual rule, cite the Part number from
`hyly_implementation_checklist_v4.0.html` in your message.*
