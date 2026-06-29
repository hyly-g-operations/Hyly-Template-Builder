# Hyly Template Builder

End-to-end Hyly email template generation from a design PDF.
Zero manual HTML. Zero LLM tokens at build time.

## What it does

1. Renders design PDF → high-resolution PNG (PyMuPDF)
2. Pixel-samples brand colors (Pillow + NumPy)
3. Writes a clone-and-patch build script (hyly_agent_v8.py)
4. Validates output (26 checks, target 0 CRIT)
5. Delivers: JSON + HTML preview + Python build script

## Project Structure

```
hyly-template-builder/
├── agent/
│   └── hyly_agent_v8.py              ← core engine (never changes)
├── master/
│   └── Master_Template__04_22_1623.json  ← canonical clone source
├── builds/
│   └── stella_eblast_v1/
│       ├── build_stella_eblast_v1.py     ← build script
│       └── outputs/
│           ├── Stella_Marina_Del_Rey__E-Blast_V1.json
│           └── Stella_Marina_Del_Rey__E-Blast_V1.html
├── skills/
│   └── SKILL.md                      ← hyly-template-builder Claude skill
├── docs/
│   ├── HOW_TO_BUILD_A_TEMPLATE_v5.md
│   ├── hyly_implementation_checklist_v4_0.html
│   └── PROJECT_UPDATE_INSTRUCTIONS.md
├── requirements.txt
└── README.md
```

## Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/yourorg/hyly-template-builder
cd hyly-template-builder

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run any build script
python builds/stella_eblast_v1/build_stella_eblast_v1.py
```

## Adding a New Property Template

1. Upload design PDF to Claude (in this project)
2. Claude pixel-samples colors + writes build script
3. Script runs in 0.0s, produces JSON + HTML
4. Commit build script to builds/[property]/

## Build Cost

| Phase              | Tokens | Cost  | Time  |
|--------------------|--------|-------|-------|
| Color extraction   | 0      | $0.00 | ~2s   |
| Script generation  | ~30K   | ~$0.20| ~10m  |
| Build execution    | 0      | $0.00 | 0.0s  |
| Every re-run after | 0      | $0.00 | 0.0s  |

## Requirements

- Python 3.8+
- PyMuPDF
- Pillow
- NumPy

## Clients

Greystar · Bozzuto · Essex

## License

Internal — Hyly.AI
