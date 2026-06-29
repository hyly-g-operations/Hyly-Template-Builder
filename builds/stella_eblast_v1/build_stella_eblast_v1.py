#!/usr/bin/env python3
"""
Stella Marina Del Rey  —  E-Blast V1
Design ref: Stella_E-Blast_V1__1_.pdf
Colors pixel-sampled: 2026-06-24
Agent: hyly_agent_v8.py v8.4.0
Master: Master_Template__04_22_1623___20260422_2024.json
"""

import json, os, re, sys, time

# Resolve paths relative to this script — works on any machine
_HERE   = os.path.dirname(os.path.abspath(__file__))
_ROOT   = os.path.abspath(os.path.join(_HERE, '../../'))
sys.path.insert(0, os.path.join(_ROOT, 'agent'))

from hyly_agent_v8 import (
    clone, normalise_static_slice, assemble_nl_text1, save_and_report,
    hyblast_content_slice, hyblast_header, hyblast_address,
    hyblast_footer, hyblast_website_links,
    build_splash_html, build_bfs_section, build_text_row,
    EL_HEADER, EL_SPLASH, EL_BFS, EL_LEFT_RIGHT_IMAGES,
    EL_WEBSITE_LINKS, EL_ADDRESS, EL_FOOTER,
    STYLE3_DESIGN,
)
from copy import deepcopy

t0 = time.time()

MASTER  = os.path.join(_ROOT, 'master', 'Master_Template__04_22_1623___20260422_2024.json')
OUT_DIR = os.path.join(_HERE, 'outputs')
NAME    = 'Stella_Marina_Del_Rey__E-Blast_V1'

# ─────────────────────────────────────────────────────────────────────────────
#  BRAND COLORS  (pixel-sampled at 4× from design PDF 2026-06-24)
# ─────────────────────────────────────────────────────────────────────────────
BG   = '#F4EFE6'   # warm cream  — all backgrounds
TEXT = '#56483B'   # dark warm brown — all text, logo, dividers

FONT_REG  = "'Open Sans', Arial, sans-serif"
FONT_SEMI = "'Open Sans SemiBold', Arial, sans-serif"

# ─────────────────────────────────────────────────────────────────────────────
#  LOAD MASTER
# ─────────────────────────────────────────────────────────────────────────────
with open(MASTER) as f:
    master_data = json.load(f)

nl_master = next(h for h in master_data['hylets']
                 if h['type'] == 'Mktg::NewsletterHylet')

# ─────────────────────────────────────────────────────────────────────────────
#  1.  OUTLOOK HACK TOP
#      Patch bgcolor to brand cream so the outer email wrapper matches design.
# ─────────────────────────────────────────────────────────────────────────────
h_hack_top = clone(1469551839379762925, MASTER)
h_hack_top['text1'] = re.sub(
    r'bgcolor="#ffffff"',
    f'bgcolor="{BG}"',
    h_hack_top['text1']
)
h_hack_top['text1'] = re.sub(
    r'background-color:\s*#ffffff',
    f'background-color:{BG}',
    h_hack_top['text1']
)

# ─────────────────────────────────────────────────────────────────────────────
#  2.  HEADER  —  STELLA logo centred on cream bg, no "View in browser" row
# ─────────────────────────────────────────────────────────────────────────────
h_header = clone(EL_HEADER, MASTER)
h_header['text1'] = (
    f'<!-- -----------------------Header Slice Start----------------------- -->\n\n'
    f'<tr>\n'
    f'  <td align="center" valign="top" bgcolor="{BG}" '
    f'style="background-color:{BG}; padding:28px 40px 22px 40px;">'
    f'<table width="100%" border="0" align="center" cellpadding="0" cellspacing="0" '
    f'class="content-table" style="border-collapse:collapse; mso-table-lspace:0; mso-table-rspace:0;">\n'
    f'      <tr class="toggle-wrap">\n'
    f'        <td align="center" valign="top" style="padding:0;">\n'
    f'<a href="#" style="color:{TEXT}; text-decoration:none;" target="_blank">'
    f' <img src="#" width="120" height="auto" alt="Stella" border="0" '
    f'style="display:block; max-width:100%;"> </a> </td>\n'
    f'      </tr>\n'
    f'    </table></td>\n'
    f'</tr>\n'
    f'<!-- -----------------------Header Slice End----------------------- -->\n\n'
)
normalise_static_slice(h_header)
h_header['hyblast']  = None
h_header['position'] = 2

# ─────────────────────────────────────────────────────────────────────────────
#  3.  SPLASH  —  full-bleed palm tree photo (design-locked)
# ─────────────────────────────────────────────────────────────────────────────
h_splash = clone(EL_SPLASH, MASTER)
h_splash['text1'] = build_splash_html(
    img_src   = '#',
    link_url  = '#',
    alt       = 'Stella Marina Del Rey',
    width     = 600,
    height    = 'auto',
    padding   = '0',
    bg        = BG,
    edit_id   = 'splash_image_large',
    label     = 'Splash Image',
    dimension = '600xauto',
)
# Replace master CDN img src with placeholder
h_splash['text1'] = re.sub(
    r'src="https://cdn-media\.hy\.ly/[^"]*"',
    'src="#"',
    h_splash['text1']
)
h_splash['hyblast']  = hyblast_content_slice()
h_splash['style3']   = STYLE3_DESIGN
h_splash['position'] = 3

# ─────────────────────────────────────────────────────────────────────────────
#  4.  BFS  —  cream bg, centred title + body + CTA text link (no button)
# ─────────────────────────────────────────────────────────────────────────────
_cta_link_row = (
    f'            <tr class="toggle-wrap">\n'
    f'              <td valign="top" align="center" style="padding:0 0 40px 0;">\n'
    f'<a href="#" hyly-type="link" hyly-label="CTA" hyly-edit="cta_btn"\n'
    f'style="color:{TEXT}; display:inline; font-family:{FONT_REG}; font-size:11px;\n'
    f'letter-spacing:3px; line-height:24PX; text-decoration:underline;\n'
    f'text-transform:uppercase;" hyly-display="block">LOREM IPSUM</a> </td>\n'
    f'            </tr>\n'
)

_bfs_rows = (
    build_text_row(
        content     = 'LOREM IPSUM DOLOR',
        edit_id     = 'splash_title',
        label       = 'Title',
        color       = TEXT,
        font        = FONT_SEMI,
        font_size   = '20px',
        line_height = '26px',
        padding     = '4px 0 20px 0',
        extra_style = ' letter-spacing:5px; text-transform:uppercase; text-align:center;',
    ) +
    build_text_row(
        content     = ('Lorem ipsum dolor sit amet, consectetur adipiscing elit, '
                       'sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. '
                       'Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris '
                       'nisi ut aliquip ex ea commodo consequat.'),
        edit_id     = 'full_body_text',
        label       = 'Body',
        color       = TEXT,
        font        = FONT_REG,
        font_size   = '13px',
        line_height = '20px',
        padding     = '0 20px 28px 20px',
        extra_style = ' text-align:center;',
        is_html     = True,
    ) +
    _cta_link_row
)

h_bfs = clone(EL_BFS, MASTER)
h_bfs['text1'] = build_bfs_section(
    bg_color      = BG,
    outer_padding = '44px 40px 0 40px',
    rows_html     = _bfs_rows,
    slice_label   = 'Background Full Section',
)
h_bfs['hyblast']  = hyblast_content_slice()
h_bfs['style3']   = STYLE3_DESIGN
h_bfs['position'] = 4

# ─────────────────────────────────────────────────────────────────────────────
#  5.  LEFT + RIGHT IMAGES  —  equal 2-col grid (sofa | fitness)
# ─────────────────────────────────────────────────────────────────────────────
_W = 290
_H = 290

h_grid = clone(EL_LEFT_RIGHT_IMAGES, MASTER)
h_grid['text1'] = (
    f'<!-- -----------------------Left + Right Images Slice Start----------------------- -->\n\n'
    f'<tr hyly-slice-name="Left + Right Images">\n'
    f'  <td align="left" valign="top" bgcolor="{BG}" '
    f'style="background-color:{BG};"><table width="100%" border="0" align="center" '
    f'cellpadding="0" cellspacing="0" class="content-table" '
    f'style="border-collapse:collapse; mso-table-lspace:0; mso-table-rspace:0;">\n'
    f'      <tr class="toggle-wrap-all">\n'
    f'        <td align="center" valign="top" style="padding:6px 0 0 0;">'
    f'<table width="584" border="0" align="center" cellpadding="0" cellspacing="0" '
    f'class="content-table" style="border-collapse:collapse; mso-table-lspace:0; mso-table-rspace:0;">\n'
    f'            <tr class="two-column">\n'
    f'              <td width="{_W}" align="center" valign="top" class="column" '
    f'hyly-edit="left_Image" hyly-label="Left Image" hyly-type="image" '
    f'hyly-display="block" hyly-dimension="{_W}x{_H}" '
    f'style="padding:0 2px 0 0; line-height:0; font-size:0;">\n'
    f'<a href="#" style="color:#0000FF; text-decoration:none;" target="_blank">'
    f'<img src="#" width="{_W}" height="{_H}" alt="Left Image" border="0" '
    f'style="display:block; max-width:100%;"></a></td>\n'
    f'              <td width="{_W}" align="center" valign="top" class="column" '
    f'hyly-edit="right_Image" hyly-label="Right Image" hyly-type="image" '
    f'hyly-display="block" hyly-dimension="{_W}x{_H}" '
    f'style="padding:0 0 0 2px; line-height:0; font-size:0;">\n'
    f'<a href="#" style="color:#0000FF; text-decoration:none;" target="_blank">'
    f'<img src="#" width="{_W}" height="{_H}" alt="Right Image" border="0" '
    f'style="display:block; max-width:100%;"></a></td>\n'
    f'            </tr>\n'
    f'          </table></td>\n'
    f'      </tr>\n'
    f'    </table></td>\n'
    f'</tr>\n'
    f'<!-- -----------------------Left + Right Images Slice End----------------------- -->\n\n'
)
h_grid['hyblast']  = hyblast_content_slice()
h_grid['style3']   = STYLE3_DESIGN
h_grid['position'] = 5

# ─────────────────────────────────────────────────────────────────────────────
#  6.  WEBSITE LINKS  —  divider + star icon + WEBSITE|INSTAGRAM|FACEBOOK
#      Static slice: normalised (no hyly-* attrs in text1).
# ─────────────────────────────────────────────────────────────────────────────
h_wl = clone(EL_WEBSITE_LINKS, MASTER)
h_wl['text1'] = (
    f'<!-- \nWebsite Links Block\n-->\n'
    f'<tr>\n'
    f'  <td align="left" valign="top" bgcolor="{BG}" '
    f'style="background-color:{BG}; padding:0; border-top:1px solid {TEXT};">'
    f'<table width="100%" border="0" align="center" cellpadding="0" cellspacing="0" '
    f'class="content-table" style="border-collapse:collapse; mso-table-lspace:0; mso-table-rspace:0;">\n'
    f'      <!-- star icon -->\n'
    f'      <tr>\n'
    f'        <td align="center" valign="top" style="padding:24px 0 14px 0;">\n'
    f'<img src="#" width="16" height="16" alt="*" border="0" '
    f'style="display:block; margin:0 auto;"> </td>\n'
    f'      </tr>\n'
    f'      <!-- social links -->\n'
    f'      <tr>\n'
    f'        <td align="center" valign="top" style="padding:0 20px 20px 20px;">'
    f'<table border="0" cellpadding="0" cellspacing="0" align="center" '
    f'style="border-collapse:collapse;">\n'
    f'            <tr>\n'
    f'              <td align="center" valign="middle" style="padding:0 10px;">\n'
    f'<a href="#" style="color:{TEXT}; text-decoration:none; '
    f'font-family:{FONT_REG}; font-size:9px; letter-spacing:2px; text-transform:uppercase;" '
    f'target="_blank">WEBSITE</a></td>\n'
    f'              <td align="center" valign="middle" '
    f'style="color:{TEXT}; font-family:{FONT_REG}; font-size:9px; padding:0 2px;">|</td>\n'
    f'              <td align="center" valign="middle" style="padding:0 10px;">\n'
    f'<a href="#" style="color:{TEXT}; text-decoration:none; '
    f'font-family:{FONT_REG}; font-size:9px; letter-spacing:2px; text-transform:uppercase;" '
    f'target="_blank">INSTAGRAM</a></td>\n'
    f'              <td align="center" valign="middle" '
    f'style="color:{TEXT}; font-family:{FONT_REG}; font-size:9px; padding:0 2px;">|</td>\n'
    f'              <td align="center" valign="middle" style="padding:0 10px;">\n'
    f'<a href="#" style="color:{TEXT}; text-decoration:none; '
    f'font-family:{FONT_REG}; font-size:9px; letter-spacing:2px; text-transform:uppercase;" '
    f'target="_blank">FACEBOOK</a></td>\n'
    f'            </tr>\n'
    f'          </table></td>\n'
    f'      </tr>\n'
    f'    </table></td>\n'
    f'</tr>\n'
)
normalise_static_slice(h_wl)
h_wl['position'] = 6

# ─────────────────────────────────────────────────────────────────────────────
#  7.  ADDRESS  —  13488 W Maxella Ave., Marina Del Rey, CA 90292
# ─────────────────────────────────────────────────────────────────────────────
h_address = clone(EL_ADDRESS, MASTER)
h_address['text1'] = (
    f'<!-- \nAddress Block\n-->\n'
    f'<tr>\n'
    f'  <td align="left" valign="top" bgcolor="{BG}" '
    f'style="background-color:{BG}; padding:0;">'
    f'<table width="100%" border="0" align="center" cellpadding="0" cellspacing="0" '
    f'class="content-table" style="border-collapse:collapse; mso-table-lspace:0; mso-table-rspace:0;">\n'
    f'      <tr>\n'
    f'        <td align="center" valign="top" '
    f'style="color:{TEXT}; font-family:{FONT_REG}; font-size:11px; '
    f'line-height:18px; letter-spacing:0.5px; padding:0 20px 2px 20px;">'
    f'13488 W Maxella Ave.</td>\n'
    f'      </tr>\n'
    f'      <tr>\n'
    f'        <td align="center" valign="top" '
    f'style="color:{TEXT}; font-family:{FONT_REG}; font-size:11px; '
    f'line-height:18px; letter-spacing:0.5px; padding:0 20px 20px 20px;">'
    f'Marina Del Rey, CA 90292</td>\n'
    f'      </tr>\n'
    f'    </table></td>\n'
    f'</tr>\n'
)
normalise_static_slice(h_address)
h_address['hyblast']  = None
h_address['position'] = 7

# ─────────────────────────────────────────────────────────────────────────────
#  8.  FOOTER  —  VIEW IN BROWSER | LEGAL | UNSUBSCRIBE
# ─────────────────────────────────────────────────────────────────────────────
h_footer = clone(EL_FOOTER, MASTER)
h_footer['text1'] = (
    f'<!-- \nFooter\n-->\n'
    f'<tr>\n'
    f'  <td align="left" valign="top" bgcolor="{BG}" '
    f'style="background-color:{BG}; padding:0;">'
    f'<table width="100%" border="0" align="center" cellpadding="0" cellspacing="0" '
    f'class="content-table" style="border-collapse:collapse; mso-table-lspace:0; mso-table-rspace:0;">\n'
    f'      <tr>\n'
    f'        <td align="center" valign="top" style="padding:0 20px 28px 20px;">'
    f'<table border="0" cellpadding="0" cellspacing="0" align="center" '
    f'style="border-collapse:collapse;">\n'
    f'            <tr>\n'
    f'              <td align="center" valign="middle" style="padding:0 8px;">\n'
    f'<a href="{{%email_url%}}" '
    f'style="color:{TEXT}; text-decoration:underline; font-family:{FONT_REG}; '
    f'font-size:9px; letter-spacing:1.5px; text-transform:uppercase;" '
    f'target="_blank">VIEW IN BROWSER</a></td>\n'
    f'              <td align="center" valign="middle" '
    f'style="color:{TEXT}; font-family:{FONT_REG}; font-size:9px; padding:0 2px;">|</td>\n'
    f'              <td align="center" valign="middle" style="padding:0 8px;">\n'
    f'<a href="#" '
    f'style="color:{TEXT}; text-decoration:underline; font-family:{FONT_REG}; '
    f'font-size:9px; letter-spacing:1.5px; text-transform:uppercase;" '
    f'target="_blank">LEGAL</a></td>\n'
    f'              <td align="center" valign="middle" '
    f'style="color:{TEXT}; font-family:{FONT_REG}; font-size:9px; padding:0 2px;">|</td>\n'
    f'              <td align="center" valign="middle" style="padding:0 8px;">\n'
    f'<a href="{{%unsubscribe_url%}}" '
    f'style="color:{TEXT}; text-decoration:underline; font-family:{FONT_REG}; '
    f'font-size:9px; letter-spacing:1.5px; text-transform:uppercase;" '
    f'target="_blank">UNSUBSCRIBE</a></td>\n'
    f'            </tr>\n'
    f'          </table></td>\n'
    f'      </tr>\n'
    f'    </table></td>\n'
    f'</tr>\n'
)
normalise_static_slice(h_footer)
h_footer['hyblast']  = None
h_footer['position'] = 8

# ─────────────────────────────────────────────────────────────────────────────
#  9.  OUTLOOK HACK BOTTOM
# ─────────────────────────────────────────────────────────────────────────────
h_hack_bot = clone(1518629348319962805, MASTER)

# ─────────────────────────────────────────────────────────────────────────────
#  10. NEWSLETTER HYLET  —  assembled last
# ─────────────────────────────────────────────────────────────────────────────
h_nl = clone(1435946305177981433, MASTER)
h_nl['style3']  = None      # CRIT: must be null
h_nl['title1']  = 'Stella Marina Del Rey — E-Blast'

h_nl['text1'] = assemble_nl_text1(
    shell_html    = nl_master['text1'],
    slice_text1s  = [
        h_hack_top['text1'],
        h_header['text1'],
        h_splash['text1'],
        h_bfs['text1'],
        h_grid['text1'],
        h_wl['text1'],
        h_address['text1'],
        h_footer['text1'],
        h_hack_bot['text1'],
    ],
)

# ─────────────────────────────────────────────────────────────────────────────
#  ASSEMBLE OUTPUT
# ─────────────────────────────────────────────────────────────────────────────
output = {
    **{k: v for k, v in master_data.items() if k != 'hylets'},
    'hylets': [
        h_hack_top,
        h_nl,
        h_header,
        h_splash,
        h_bfs,
        h_grid,
        h_wl,
        h_address,
        h_footer,
        h_hack_bot,
    ],
}

save_and_report(output, NAME, OUT_DIR, t0=t0,
                macro_overrides={
                    '{%suborg.font_family%}': f"{FONT_REG}",
                })