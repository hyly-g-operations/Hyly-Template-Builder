#!/usr/bin/env python3
# ─────────────────────────────────────────────────────────────────────────────
#  HYLY EMAIL TEMPLATE AGENT  v8.4.0
#  Master reference : Master_Template__04_28_1433  (2026-06-02)
#  Studied templates: Community_Update_Email, Custom_Template_2, Custom_Template_3
# ─────────────────────────────────────────────────────────────────────────────
#
#  KEY FINDINGS FROM REAL PRODUCTION TEMPLATES
#  ────────────────────────────────────────────
#  1. hyblast can be None on content slices — custom-built templates often have
#     hyblast=None even on slices with hyly-edit attrs. The hyblast pool is for
#     campaign-time editing. If a template is DESIGN-ONLY (not campaign-editable),
#     hyblast=None is valid. Only set hyblast when the slice needs campaign editing.
#
#  2. Custom el_ids are real — production templates use el_ids NOT in the master
#     (e.g. 1865856692340586933 for Hero, 1865856731589758664 for The Residences,
#     1778096947453761000 for CTA, 1734975170600000000 for Middle Splash).
#     These are property-specific custom slices cloned from real builds.
#
#  3. Static slice positions vary — Address at pos=11 (Community Update) vs pos=8
#     (Custom Template 2). Position is flexible except Header=2, NL=2.
#
#  4. Static slices can have zero hyblast AND full custom HTML — Community Update
#     Address/Footer are completely custom (not master clones). This is valid.
#
#  5. Hack Bottom position varies — 1654609492 (master standard) or 1779419646
#     (Custom Templates 2/3). Either is valid; validator checks presence only.
#
#  6. hyly-edit attr names are custom per build — e.g. 'Title-Text-1',
#     'Main-Content-Text-1', 'Hero-Image-1', 'pretitle', 'body-text1',
#     'residences-logo', 'apartmemt-details'. Build with meaningful names.
#
#  7. Same el_id, different labels — el_id=1734975173062781816 (BFS) used as
#     both 'YOUR STUDIO AWAITS' and 'The Residences' in the same template.
#     The label field carries the semantic identity; el_id just picks the slice type.
#
#  8. CTA border-radius is used in production — border-radius:50px on pill buttons.
#
#  9. Address slice can use {%suborg.*%} macros directly — phone, email, address
#     macros are resolved at send time.
#
#  10. Validator is LENIENT on hyblast=None for custom builds. The CRIT check only
#      fires on the old {type/value} schema. None is always valid.
#
#  BUILD RULES (unchanged from v8.3):
#    1. clone-and-patch only for master slices
#    2. hyblast_from_master() for master slices; custom slices may use None
#    3. style3 from master; custom slices use {"edit_time":"design","slice_repeat":"+1"}
#    4. normalise_static_slice() on Header, Address, Footer, Website Links
#    5. h_nl['style3'] = None
#    6. assemble_nl_text1() for NL text1
#    7. 0 CRIT before handoff
# ─────────────────────────────────────────────────────────────────────────────

from __future__ import annotations
import json, os, re, sys, time, argparse
from copy import deepcopy
from typing import List, Optional, Tuple

__version__ = "8.4.0"

DEFAULT_MASTER_PATH = '/mnt/user-data/uploads/Master_Template__04_28_1433__-___20260602_1529.json'


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 1 · PIXEL ANALYSER
# ══════════════════════════════════════════════════════════════════════════════

def analyse_image(image_path: str) -> Optional[dict]:
    """Pixel-sample brand colors from a rendered design PNG. Requires Pillow + numpy."""
    try:
        from PIL import Image
        import numpy as np
        img = np.array(Image.open(image_path).convert('RGB'))
        H, W = img.shape[:2]

        def hex_(rgb):
            return f"#{int(rgb[0]):02x}{int(rgb[1]):02x}{int(rgb[2]):02x}"

        def sample(y, x, box=8):
            r = img[max(0,y-box):y+box+1, max(0,x-box):x+box+1]
            return hex_(r.mean(axis=(0,1)))

        def dark_pixels_color(y1, y2, x1=None, x2=None, threshold=150):
            if x1 is None: x1 = W // 4
            if x2 is None: x2 = 3 * W // 4
            band = img[y1:y2, x1:x2]
            dark = band[band.max(axis=2) < threshold]
            return hex_(dark.mean(axis=0)) if len(dark) else None

        return {'size': (W, H), 'sample': sample,
                'dark_pixels_color': dark_pixels_color, 'img': img, 'hex_': hex_}
    except ImportError:
        print('[analyse_image] pip install Pillow numpy', file=sys.stderr)
        return None


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 2 · FONT CSS CONSTANTS
# ══════════════════════════════════════════════════════════════════════════════

FONT_CSS_OPENSANS = """@font-face {
    font-family: 'Open Sans SemiBold';
    src: url('https://s3.amazonaws.com/fonts.hy.ly/Common+Fonts/OpenSans+SemiBold/OpenSans-SemiBold.eot');
    src: url('https://s3.amazonaws.com/fonts.hy.ly/Common+Fonts/OpenSans+SemiBold/OpenSans-SemiBold.eot?#iefix') format('embedded-opentype'),
        url('https://s3.amazonaws.com/fonts.hy.ly/Common+Fonts/OpenSans+SemiBold/OpenSans-SemiBold.woff2') format('woff2'),
        url('https://s3.amazonaws.com/fonts.hy.ly/Common+Fonts/OpenSans+SemiBold/OpenSans-SemiBold.woff') format('woff'),
        url('https://s3.amazonaws.com/fonts.hy.ly/Common+Fonts/OpenSans+SemiBold/OpenSans-SemiBold.ttf') format('truetype'),
        url('https://s3.amazonaws.com/fonts.hy.ly/Common+Fonts/OpenSans+SemiBold/OpenSans-SemiBold.svg#OpenSans-SemiBold') format('svg');
    font-weight:600; font-style:normal; font-display:swap;
}
@font-face {
    font-family: 'Open Sans';
    src: url('https://s3.amazonaws.com/fonts.hy.ly/Common+Fonts/OpenSans+Regular/OpenSans-Regular.eot');
    src: url('https://s3.amazonaws.com/fonts.hy.ly/Common+Fonts/OpenSans+Regular/OpenSans-Regular.eot?#iefix') format('embedded-opentype'),
        url('https://s3.amazonaws.com/fonts.hy.ly/Common+Fonts/OpenSans+Regular/OpenSans-Regular.woff2') format('woff2'),
        url('https://s3.amazonaws.com/fonts.hy.ly/Common+Fonts/OpenSans+Regular/OpenSans-Regular.woff') format('woff'),
        url('https://s3.amazonaws.com/fonts.hy.ly/Common+Fonts/OpenSans+Regular/OpenSans-Regular.ttf') format('truetype'),
        url('https://s3.amazonaws.com/fonts.hy.ly/Common+Fonts/OpenSans+Regular/OpenSans-Regular.svg#OpenSans-Regular') format('svg');
    font-weight:normal; font-style:normal; font-display:swap;
}"""

FONT_CSS_ARQ = """@font-face{font-family:'Idlewild Book';src:url('https://s3.us-east-1.amazonaws.com/fonts.hy.ly/Common%2BFonts/Idlewild-Book/Idlewild-Book.eot');src:url('https://s3.us-east-1.amazonaws.com/fonts.hy.ly/Common%2BFonts/Idlewild-Book/Idlewild-Book.eot?#iefix') format('embedded-opentype'),url('https://s3.us-east-1.amazonaws.com/fonts.hy.ly/Common%2BFonts/Idlewild-Book/Idlewild-Book.woff2') format('woff2'),url('https://s3.us-east-1.amazonaws.com/fonts.hy.ly/Common%2BFonts/Idlewild-Book/Idlewild-Book.woff') format('woff'),url('https://s3.us-east-1.amazonaws.com/fonts.hy.ly/Common%2BFonts/Idlewild-Book/Idlewild-Book.ttf') format('truetype');font-weight:normal;font-style:normal;font-display:swap;}"""

FONT_CSS_POPPINS = """@font-face{font-family:'Poppins-Regular';src:url('https://s3.us-east-1.amazonaws.com/fonts.hy.ly/Common+Fonts/Poppins+Regular/Poppins-Regular.eot');src:url('https://s3.us-east-1.amazonaws.com/fonts.hy.ly/Common+Fonts/Poppins+Regular/Poppins-Regular.eot?#iefix') format('embedded-opentype'),url('https://s3.us-east-1.amazonaws.com/fonts.hy.ly/Common+Fonts/Poppins+Regular/Poppins-Regular.woff2') format('woff2'),url('https://s3.us-east-1.amazonaws.com/fonts.hy.ly/Common+Fonts/Poppins+Regular/Poppins-Regular.woff') format('woff'),url('https://s3.us-east-1.amazonaws.com/fonts.hy.ly/Common+Fonts/Poppins+Regular/Poppins-Regular.ttf') format('truetype');font-weight:normal;font-style:normal;font-display:swap;}"""


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 3 · EL_ID CONSTANTS & SLICE REGISTRY
# ══════════════════════════════════════════════════════════════════════════════

# ── Framework hylets ─────────────────────────────────────────────────────────
EL_OUTLOOK_HACK_TOP    = 1469551839379762925
EL_NEWSLETTER          = 1435946305177981433
EL_OUTLOOK_HACK_BOTTOM = 1518629348319962805

# ── Static slices ────────────────────────────────────────────────────────────
EL_HEADER              = 1518629337822288213
EL_ADDRESS             = 1528530522673179898
EL_FOOTER              = 1518629344525916997
EL_WEBSITE_LINKS       = 1528530387453558443

# ── Content slices (all from master) ─────────────────────────────────────────
EL_TITLE               = 1518629340901754194
EL_SPLASH              = 1734975160541898317
EL_SUBTITLE            = 1734975163607742755
EL_BODY                = 1734975166571527308
EL_CTA                 = 1734975169506862680
EL_2CTA                = 1734983783029015889
EL_BFS                 = 1734975173062781816   # Background Full Section
EL_FOUR_COL            = 1734975179453361766
EL_THREE_COL           = 1734975184312524880
EL_LEFT_RIGHT_IMAGES   = 1734975191440592124
EL_LEFT_IMG_RIGHT_BODY = 1734975196165893555
EL_RIGHT_IMG_LEFT_BODY = 1734975201268151945
EL_LEFT_IMG_RIGHT_BG   = 1734975206656028474
EL_RIGHT_IMG_LEFT_BG   = 1734975374019319933
EL_LEFT_RIGHT_BODY     = 1734975379720760100
EL_LEFT_RIGHT_BODY_BG  = 1734975385065135185
EL_DISCLAIMER          = 1734975426765796736

# ── Master slice labels ───────────────────────────────────────────────────────
SLICE_LABELS = {
    EL_OUTLOOK_HACK_TOP:    'Outlook Hack Top',
    EL_NEWSLETTER:          'NewsletterHylet',
    EL_HEADER:              'Header',
    EL_TITLE:               'Title',
    EL_SPLASH:              'Splash',
    EL_SUBTITLE:            'Subtitle',
    EL_BODY:                'Body',
    EL_CTA:                 'CTA',
    EL_2CTA:                '2 CTA',
    EL_BFS:                 'Background Full Section',
    EL_FOUR_COL:            'Four Column Layout',
    EL_THREE_COL:           'Three Column Layout',
    EL_LEFT_RIGHT_IMAGES:   'Left + Right Images',
    EL_LEFT_IMG_RIGHT_BODY: 'Left Image + Right Body',
    EL_RIGHT_IMG_LEFT_BODY: 'Right Image + Left Body',
    EL_LEFT_IMG_RIGHT_BG:   'Left Image + Right Body with Background',
    EL_RIGHT_IMG_LEFT_BG:   'Right Image + Left Body with Background',
    EL_LEFT_RIGHT_BODY:     'Left + Right Body',
    EL_LEFT_RIGHT_BODY_BG:  'Left + Right Body with Background',
    EL_DISCLAIMER:          'Disclaimer',
    EL_WEBSITE_LINKS:       'Website Links',
    EL_ADDRESS:             'Address',
    EL_FOOTER:              'Footer',
    EL_OUTLOOK_HACK_BOTTOM: 'Outlook Hack Bottom',
}

# Static slices — normalise_static_slice() applied, zero hyly-* in text1
STATIC_SLICE_LABELS = {'Header', 'Address', 'Footer', 'Website Links'}

# Content slices — style3 = design+repeat
CONTENT_SLICE_EL_IDS = {
    EL_TITLE, EL_SPLASH, EL_SUBTITLE, EL_BODY, EL_CTA, EL_2CTA, EL_BFS,
    EL_FOUR_COL, EL_THREE_COL, EL_LEFT_RIGHT_IMAGES,
    EL_LEFT_IMG_RIGHT_BODY, EL_RIGHT_IMG_LEFT_BODY,
    EL_LEFT_IMG_RIGHT_BG, EL_RIGHT_IMG_LEFT_BG,
    EL_LEFT_RIGHT_BODY, EL_LEFT_RIGHT_BODY_BG, EL_DISCLAIMER,
}

# Standard style3 values
STYLE3_CLONE        = '{"edit_time":"clone"}'
STYLE3_CLONE_REPEAT = '{"edit_time":"clone","slice_repeat":"+1"}'
STYLE3_DESIGN       = '{"edit_time":"design","slice_repeat":"+1"}'


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 4 · MASTER ACCESS HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def load_master(master_path: str = DEFAULT_MASTER_PATH) -> dict:
    with open(master_path) as f:
        return json.load(f)


def clone(el_id: int, master_path: str = DEFAULT_MASTER_PATH) -> dict:
    """Deep-copy a hylet from master. ALWAYS use this for master slices."""
    master = load_master(master_path)
    h = next((x for x in master['hylets'] if x['el_id'] == el_id), None)
    if h is None:
        raise ValueError(f'el_id {el_id} not found in {master_path}')
    return deepcopy(h)


def hyblast_from_master(el_id: int, master_path: str = DEFAULT_MASTER_PATH) -> Optional[str]:
    """Return hyblast JSON string verbatim from master (or None if absent)."""
    master = load_master(master_path)
    h = next((x for x in master['hylets'] if x['el_id'] == el_id), None)
    if h is None:
        raise ValueError(f'el_id {el_id} not found in {master_path}')
    return h.get('hyblast')  # Returns None if absent — that is valid


def make_custom_hylet(el_id: int, label: str, position: int,
                      text1: str, style3: str = STYLE3_DESIGN,
                      hyblast: str = None) -> dict:
    """
    Build a hylet shell for a CUSTOM slice (el_id not in master).

    Used for property-specific slices like:
      - Hero image (el_id=1865856692340586933)
      - The Residences section (el_id=1865856731589758664)
      - Custom middle splash, custom CTA, etc.

    Args:
        el_id    : Unique identifier from the source template
        label    : Descriptive label (e.g. 'Hero', 'The Residences')
        position : Hylet position integer
        text1    : Full HTML for this slice
        style3   : JSON string — default design+repeat
        hyblast  : Hyblast pool JSON string or None (None is valid for design-only)

    Returns: complete hylet dict ready to insert into output['hylets']
    """
    return {
        "type":       "Mktg::NltCustomHylet",
        "group_id":   None,
        "el_id":      el_id,
        "row_id":     None,
        "column_id":  None,
        "column":     "L2/3",
        "span":       3.0,
        "offset":     0,
        "section":    "boxed",
        "position":   position,
        "editable":   True,
        "label":      label,
        "title1":     None,
        "title2":     "custom_html",
        "title3":     None,
        "text1":      text1,
        "text2":      None,
        "text3":      None,
        "style1":     None,
        "style2":     None,
        "style3":     style3,
        "value1":     0,
        "value2":     0,
        "value3":     0,
        "flag1":      False,
        "flag2":      False,
        "flag3":      True,
        "url1":       None,
        "url2":       None,
        "url3":       None,
        "fan_gate":   2,
        "hyblast":    hyblast,
        "portfolios": [],
    }


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 5 · CANONICAL HYBLAST POOLS
#  Source: master 04/28 1433 — verified verbatim
# ══════════════════════════════════════════════════════════════════════════════

# Universal content-slice pool (ALL master content slices share this)
CONTENT_HYBLAST_POOL = {
    "splash_title":       {"text_enabled": "1", "text_custom_label": "Title"},
    "splash_image_large": {
        "img_url_enabled": "0", "img_url_custom_label": "Splash Image Large > Img Url",
        "img_src_enabled": "1", "img_src_custom_label": "Image",
        "img_alt_enabled": "0", "img_alt_custom_label": "Splash Image Large > Img Alt",
        "img_width_enabled": "0", "img_width_custom_label": "Splash Image Large > Img Width",
        "img_height_enabled": "0", "img_height_custom_label": "Splash Image Large > Img Height",
    },
    "subtitle_text":  {"text_enabled": "1", "text_custom_label": "Subtitle"},
    "full_body_text": {"text_enabled": "1", "text_custom_label": "Body"},
    "cta_btn": {
        "btn_url_enabled": "1", "btn_url_custom_label": "CTA URL",
        "btn_text_enabled": "1", "btn_text_custom_label": "CTA Text",
    },
    "disclaimer": {"text_enabled": "1", "text_custom_label": "Disclaimer"},
    "cta_btn1": {"btn_url_enabled": "1", "btn_url_custom_label": "#1 CTA Button URL",
                 "btn_text_enabled": "1", "btn_text_custom_label": "#1 CTA Button Text"},
    "cta_btn2": {"btn_url_enabled": "1", "btn_url_custom_label": "#2 CTA Button URL",
                 "btn_text_enabled": "1", "btn_text_custom_label": "#2 CTA Button Text"},
    "cta_btn3": {"btn_url_enabled": "1", "btn_url_custom_label": "#3 CTA Button URL",
                 "btn_text_enabled": "1", "btn_text_custom_label": "#3 CTA Button Text"},
    "cta_btn4": {"btn_url_enabled": "1", "btn_url_custom_label": "#4 CTA Button URL",
                 "btn_text_enabled": "1", "btn_text_custom_label": "#4 CTA Button Text"},
}

HEADER_HYBLAST_POOL = {
    "header_logo": {
        "img_url_enabled": "0", "img_url_custom_label": "Header Logo > Img Url",
        "img_src_enabled": "0", "img_src_custom_label": "Header Logo > Img Src",
        "img_alt_enabled": "0", "img_alt_custom_label": "Header Logo > Img Alt",
        "img_width_enabled": "0", "img_width_custom_label": "Header Logo > Img Width",
        "img_height_enabled": "0", "img_height_custom_label": "Header Logo > Img Height",
    }
}

ADDRESS_HYBLAST_POOL = {
    "property_name":    {"text_enabled": "0", "text_custom_label": "Property Name > Text"},
    "property_address": {"text_enabled": "0", "text_custom_label": "Property Address > Text"},
    "property_phone": {
        "link_url_enabled": "0", "link_url_custom_label": "Property Phone > Link Url",
        "link_text_enabled": "0", "link_text_custom_label": "Property Phone > Link Text",
    },
    "property_email": {
        "link_url_enabled": "0", "link_url_custom_label": "Property Email > Link Url",
        "link_text_enabled": "0", "link_text_custom_label": "Property Email > Link Text",
    },
}

FOOTER_HYBLAST_POOL = {
    "company_logo": {
        "img_url_enabled": "0", "img_url_custom_label": "Company Logo > Img Url",
        "img_src_enabled": "0", "img_src_custom_label": "Company Logo > Img Src",
        "img_alt_enabled": "0", "img_alt_custom_label": "Company Logo > Img Alt",
        "img_width_enabled": "0", "img_width_custom_label": "Company Logo > Img Width",
        "img_height_enabled": "0", "img_height_custom_label": "Company Logo > Img Height",
    }
}

WEBSITE_LINKS_HYBLAST_POOL = {
    "floor_plans_link": {
        "link_url_enabled": "0", "link_url_custom_label": "Floor Plans Link > Link Url",
        "link_text_enabled": "0", "link_text_custom_label": "Floor Plans Link > Link Text",
    },
    "amenities_link": {
        "link_url_enabled": "0", "link_url_custom_label": "Amenities Link > Link Url",
        "link_text_enabled": "0", "link_text_custom_label": "Amenities Link > Link Text",
    },
    "gallery_link": {
        "link_url_enabled": "0", "link_url_custom_label": "Gallery Link > Link Url",
        "link_text_enabled": "0", "link_text_custom_label": "Gallery Link > Link Text",
    },
    "neighborhood_link": {
        "link_url_enabled": "0", "link_url_custom_label": "Neighborhood Link > Link Url",
        "link_text_enabled": "0", "link_text_custom_label": "Neighborhood Link > Link Text",
    },
    "contact_us_link": {
        "link_url_enabled": "0", "link_url_custom_label": "Contact Us Link > Link Url",
        "link_text_enabled": "0", "link_text_custom_label": "Contact Us Link > Link Text",
    },
}


def hyblast_content_slice() -> str:
    return json.dumps(deepcopy(CONTENT_HYBLAST_POOL))

def hyblast_header() -> str:
    return json.dumps(deepcopy(HEADER_HYBLAST_POOL))

def hyblast_address() -> str:
    return json.dumps(deepcopy(ADDRESS_HYBLAST_POOL))

def hyblast_footer() -> str:
    return json.dumps(deepcopy(FOOTER_HYBLAST_POOL))

def hyblast_website_links() -> str:
    return json.dumps(deepcopy(WEBSITE_LINKS_HYBLAST_POOL))


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 6 · HTML UTILITIES
# ══════════════════════════════════════════════════════════════════════════════

def strip_hyly_attrs(html: str) -> str:
    """Remove ALL hyly-* attributes from HTML. Required for NL text1 assembly."""
    return re.sub(r'\s+hyly-[a-zA-Z\-]+=(?:"[^"]*"|\'[^\']*\')', '', html)

# Alias — used in build scripts
scrub_static_slice = strip_hyly_attrs


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 7 · STATIC SLICE NORMALISER
# ══════════════════════════════════════════════════════════════════════════════

NON_EDITABLE_LABELS = ('Header', 'Address', 'Footer')


def normalise_static_slice(hylet: dict) -> dict:
    """Strip hyly-* attrs from text1 of static slices.
    Apply to: Header, Address, Footer, Website Links.
    Does NOT clear hyblast — static slices keep their hyblast pools.
    """
    hylet['text1'] = strip_hyly_attrs(hylet.get('text1') or '')
    return hylet


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 8 · NL TEXT1 ASSEMBLY
# ══════════════════════════════════════════════════════════════════════════════

def assemble_nl_text1(shell_html: str, slice_text1s: list) -> str:
    """Rebuild NewsletterHylet text1 by stitching scrubbed slice text1s into shell.
    Strips hyly-* attrs from all slices automatically.
    Must set h_nl['style3'] = None separately after calling this.
    """
    m_open    = re.search(r'<center id="container"[^>]*>', shell_html)
    idx_close = shell_html.rfind('</center>')
    if not m_open or idx_close == -1:
        raise ValueError('shell_html must contain <center id="container">...</center>')

    envelope_head = shell_html[:m_open.end()]
    envelope_tail = shell_html[idx_close:]
    parts = '\n'.join(strip_hyly_attrs(t) for t in slice_text1s)
    new_t1 = envelope_head + '\n' + parts + '\n' + envelope_tail
    # Rule: no <br><br> between </center> and </body>
    new_t1 = re.sub(r'</center>\s*(<br\s*/?\s*>\s*)+', '</center>\n      ', new_t1)
    return new_t1


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 9 · HTML SLICE BUILDERS
#  Use these when building CUSTOM slices (not from master).
#  All produce complete <tr>...</tr> fragments ready for text1.
# ══════════════════════════════════════════════════════════════════════════════

def build_splash_html(img_src: str, link_url: str, alt: str = 'Feature Image',
                      width: int = 600, height: str = 'auto',
                      padding: str = '0', bg: str = None,
                      edit_id: str = 'splash_image',
                      label: str = 'Splash Image',
                      dimension: str = '600xauto') -> str:
    """Full-bleed image slice HTML. Produces a <tr> fragment for text1.

    Args:
        img_src  : CDN URL or '#' placeholder
        link_url : href on the image link
        alt      : img alt text
        width    : pixel width
        height   : pixel height or 'auto'
        padding  : td padding (default '0' for flush hero)
        bg       : optional bgcolor on outer td (e.g. property bg color)
        edit_id  : hyly-edit attribute value (descriptive: 'hero-image', 'mid-splash')
        label    : hyly-label attribute value
        dimension: hyly-dimension value
    """
    bg_attr = f' bgcolor="{bg}" style="background-color:{bg};"' if bg else ''
    h_attr  = f' height="{height}"' if height != 'auto' else ''
    return (
        f'<!-- -----------------------Splash Slice Start----------------------- -->\n\n'
        f'<tr hyly-slice-name="Splash">\n'
        f'  <td align="left" valign="top"{bg_attr}>'
        f'<table width="100%" border="0" align="center" cellpadding="0" cellspacing="0" '
        f'class="content-table" style="border-collapse:collapse; mso-table-lspace:0; mso-table-rspace:0;">\n'
        f'      <!-- ============Splash Image Element Start============ -->\n'
        f'      <tr class="toggle-wrap">\n'
        f'        <td align="center" valign="top" class="feature-image" '
        f'hyly-edit="{edit_id}" hyly-label="{label}" hyly-type="image" '
        f'style="padding:{padding};" hyly-display="block" hyly-dimension="{dimension}">\n'
        f'<a href="{link_url}" style="color:#0000FF; text-decoration:none;" target="_blank">'
        f' <img src="{img_src}" width="{width}" alt="{alt}" border="0" '
        f'style="display:block; height:auto; width:100%; max-width:100%;"{h_attr}> '
        f'</a> </td>\n'
        f'      </tr>\n'
        f'      <!-- ============Splash Image Element End============ -->\n'
        f'    </table></td>\n'
        f'</tr>\n'
        f'<!-- -----------------------Splash Slice End----------------------- -->\n\n'
    )


def build_text_row(content: str, edit_id: str, label: str,
                   color: str, font: str, font_size: str, line_height: str,
                   padding: str, extra_style: str = '',
                   is_html: bool = False, css_class: str = '') -> str:
    """Single editable text td row (<tr class="toggle-wrap">).
    Use inside BFS or custom content section builders.
    """
    editor = ' hyly-editor="html"' if is_html else ''
    cls    = f' class="{css_class}"' if css_class else ''
    return (
        f'            <tr class="toggle-wrap">\n'
        f'              <td valign="top" align="center"{cls} '
        f'hyly-edit="{edit_id}" hyly-label="{label}" hyly-type="text"{editor} '
        f'style="color:{color}; font-family:{font}; font-size:{font_size}; '
        f'line-height:{line_height}; padding:{padding};{extra_style}" '
        f'hyly-display="block">{content}</td>\n'
        f'            </tr>\n'
    )


def build_image_row(img_src: str, link_url: str, edit_id: str, label: str,
                    width: int, height, alt: str = '',
                    padding: str = '0', css_class: str = 'logo') -> str:
    """Single editable image td row (<tr class="toggle-wrap">).
    Use for logos, inline images inside BFS sections.
    """
    h_attr = f' height="{height}"' if height != 'auto' else ''
    w_style = f'width:{width}px;' if isinstance(width, int) else ''
    return (
        f'          <tr class="toggle-wrap">\n'
        f'            <td class="{css_class}" align="center" valign="top" '
        f'style="padding:{padding};" '
        f'hyly-edit="{edit_id}" hyly-label="{label}" hyly-type="image">\n'
        f'<a href="{link_url}" style="color:#0000FF; text-decoration:none;" target="_blank">'
        f' <img src="{img_src}" width="{width}"{h_attr} alt="{alt}" border="0" '
        f'style="display:block;{w_style}height:auto;"> </a> </td>\n'
        f'          </tr>\n'
    )


def build_cta_button_html(link_url: str, label_text: str,
                          bg_color: str, text_color: str, font: str,
                          edit_id: str = 'cta2',
                          font_size: str = '16px',
                          padding: str = '12px 40px',
                          border_radius: str = '',
                          outer_padding: str = '0px') -> str:
    """CTA button HTML — produces the full button table + anchor.
    border_radius: e.g. '50px' for pill buttons (seen in Custom_Template_2/3).
    """
    br = f'border-radius:{border_radius};' if border_radius else ''
    return (
        f'            <tr class="toggle-wrap">\n'
        f'              <td valign="top" align="center" style="padding:{outer_padding};">'
        f'<table class="button" cellspacing="0" cellpadding="0" border="0" align="center" '
        f'style="border-collapse:collapse; mso-table-lspace:0; mso-table-rspace:0;">\n'
        f'                  <tr>\n'
        f'                    <td valign="middle" align="center" bgcolor="{bg_color}" '
        f'style="text-align:center; padding:{padding};{br}">\n'
        f'<a href="{link_url}" hyly-type="link" hyly-label="CTA Button" '
        f'hyly-edit="{edit_id}" '
        f'style="color:{text_color}; display:block; font-family:{font}; '
        f'font-size:{font_size}; line-height:24PX; text-decoration:none; '
        f'text-transform:uppercase;" hyly-display="block">{label_text}</a> </td>\n'
        f'                  </tr>\n'
        f'                </table></td>\n'
        f'            </tr>\n'
    )


def build_bfs_section(bg_color: str, outer_padding: str,
                      rows_html: str,
                      slice_label: str = 'Background Full Section') -> str:
    """Wrap content rows in a Background Full Section <tr> shell.

    Args:
        bg_color      : CSS hex color for the section background
        outer_padding : padding on the inner <td> (e.g. '50px 30px')
        rows_html     : pre-built <tr> rows from build_text_row / build_image_row / etc.
        slice_label   : hyly-slice-name value (also displayed in editor)
    """
    return (
        f'<!-- -----------------------Background Full Section Start----------------------- -->\n\n'
        f'<tr hyly-slice-name="{slice_label}">\n'
        f'  <td align="left" valign="top">'
        f'<table width="100%" border="0" align="center" cellpadding="0" cellspacing="0" '
        f'class="content-table" style="border-collapse:collapse; mso-table-lspace:0; '
        f'mso-table-rspace:0; background:{bg_color};">\n'
        f'      <tr>\n'
        f'        <td align="left" valign="top" style="padding:{outer_padding};">'
        f'<table width="100%" border="0" align="center" cellpadding="0" cellspacing="0" '
        f'class="content-table" style="border-collapse:collapse; mso-table-lspace:0; mso-table-rspace:0;">\n'
        f'{rows_html}'
        f'          </table></td>\n'
        f'      </tr>\n'
        f'    </table></td>\n'
        f'</tr>\n'
        f'<!-- -----------------------Background Full Section End----------------------- -->\n\n'
    )


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 10 · D5 MAGAZINE GRID HELPER
# ══════════════════════════════════════════════════════════════════════════════

D5_REFERENCE_DIMENSIONS = {
    'row1_left':  (277, 154), 'row1_right': (279, 154),
    'row2_left':  (175, 211), 'row2_right': (381, 211),
}


def build_magazine_grid_d5(master_path: str, *,
                            row1_left: dict, row1_right: dict,
                            row2_left: dict, row2_right: dict,
                            link_url: str, bg_color: str = '#ffffff') -> Tuple[dict, dict]:
    """Build two hylets for D5 2-row asymmetric image grid.
    Each *_left/*_right: {url, alt, width, height}.
    Returns (row1_hylet, row2_hylet) — both use CONTENT_HYBLAST_POOL.
    """
    master = load_master(master_path)
    src = next(h for h in master['hylets'] if h['el_id'] == EL_LEFT_RIGHT_IMAGES)

    def _render_row(row_idx, left, right, bottom_pad):
        h = deepcopy(src)
        suffix = '' if row_idx == 1 else f'_row{row_idx}'
        total_w = int(left['width']) + int(right['width']) + 4
        text1 = (
            f'<!-- -----------------------Left + Right Images Slice Start (Row {row_idx})----------------------- -->\n\n'
            f'<tr hyly-slice-name="Left + Right Images">\n'
            f'  <td align="left" valign="top" bgcolor="{bg_color}" style="background-color:{bg_color};">'
            f'<table width="100%" border="0" align="center" cellpadding="0" cellspacing="0" '
            f'class="content-table" style="border-collapse:collapse; mso-table-lspace:0; mso-table-rspace:0;">\n'
            f'      <tr class="toggle-wrap-all">\n'
            f'        <td align="center" valign="top" style="padding:5px 20px {bottom_pad}px 20px;">'
            f'<table width="{total_w}" border="0" align="center" cellpadding="0" cellspacing="0" '
            f'class="content-table" style="border-collapse:collapse; mso-table-lspace:0; mso-table-rspace:0;">\n'
            f'            <tr class="two-column">\n'
            f'              <td width="{left["width"]}" align="center" valign="top" class="column" '
            f'hyly-edit="left_Image{suffix}" hyly-label="Left Image Row {row_idx}" '
            f'hyly-type="image" hyly-display="block" hyly-dimension="{left["width"]}x{left["height"]}" '
            f'style="padding:0 2px 0 0; line-height:0; font-size:0;">\n'
            f'<a href="{link_url}" style="color:#0000FF; text-decoration:none;" target="_blank">'
            f'<img src="{left["url"]}" width="{left["width"]}" height="{left["height"]}" '
            f'alt="{left["alt"]}" border="0" style="display:block; max-width:100%;"></a></td>\n'
            f'              <td width="{right["width"]}" align="center" valign="top" class="column" '
            f'hyly-edit="right_Image{suffix}" hyly-label="Right Image Row {row_idx}" '
            f'hyly-type="image" hyly-display="block" hyly-dimension="{right["width"]}x{right["height"]}" '
            f'style="padding:0 0 0 2px; line-height:0; font-size:0;">\n'
            f'<a href="{link_url}" style="color:#0000FF; text-decoration:none;" target="_blank">'
            f'<img src="{right["url"]}" width="{right["width"]}" height="{right["height"]}" '
            f'alt="{right["alt"]}" border="0" style="display:block; max-width:100%;"></a></td>\n'
            f'            </tr>\n          </table></td>\n      </tr>\n    </table></td>\n</tr>\n'
            f'<!-- -----------------------Left + Right Images Slice End (Row {row_idx})----------------------- -->\n\n'
        )
        h['text1']   = text1
        h['hyblast'] = hyblast_content_slice()
        h['style3']  = STYLE3_DESIGN
        return h

    return _render_row(1, row1_left, row1_right, 5), _render_row(2, row2_left, row2_right, 15)


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 11 · VALIDATOR  (26 checks)
# ══════════════════════════════════════════════════════════════════════════════

def _count_slice_edits(output: dict, label: str) -> Optional[int]:
    h = next((x for x in output['hylets'] if x.get('label') == label), None)
    return (h.get('text1') or '').count('hyly-edit=') if h else None


def validate(output: dict):
    """Run all 26 checks. Returns (results, errors, warnings, infos)."""
    nl     = next((h for h in output['hylets'] if h['type'] == 'Mktg::NewsletterHylet'), None)
    t1     = (nl.get('text1') or '') if nl else ''
    hb_obj = next((h for h in output['hylets'] if 'Hack Bottom' in (h.get('label') or '')), None)

    static_counts = {lbl: _count_slice_edits(output, lbl) for lbl in NON_EDITABLE_LABELS}

    checks = [
        # Static slices (CRIT 1-3)
        (static_counts['Header']  in (None, 0), 'CRIT', 'Header text1 must have 0 hyly-edit attrs'),
        (static_counts['Address'] in (None, 0), 'CRIT', 'Address text1 must have 0 hyly-edit attrs'),
        (static_counts['Footer']  in (None, 0), 'CRIT', 'Footer text1 must have 0 hyly-edit attrs'),
        # NL shell HTML (CRIT 4-9)
        (t1.count('hyly-edit=') == 0, 'CRIT', 'hyly-edit= must not appear in NL text1'),
        ('leftmargin="0"' in t1,      'CRIT', 'body leftmargin="0" missing from NL text1'),
        ('id="container"' in t1,      'CRIT', '<center id="container"> missing from NL text1'),
        ('<!DOCTYPE html>' in t1,     'CRIT', 'DOCTYPE missing from NL text1'),
        ('outlook hack top' in t1.lower(),    'CRIT', 'Outlook hack top missing in NL text1'),
        ('outlook hack bottom' in t1.lower(), 'CRIT', 'Outlook hack bottom missing in NL text1'),
        # NL required fields (CRIT 10-13)
        (bool(nl and nl.get('text2')),  'CRIT', 'NL text2 (plain text version) missing'),
        (bool(nl and nl.get('text3')),  'CRIT', 'NL text3 (metadata JSON) missing'),
        (bool(nl and nl.get('style1')), 'CRIT', 'NL style1 (@font-face CSS) missing'),
        (nl is not None and nl.get('style3') is None, 'CRIT', 'NL style3 must be null'),
        # Positional contracts (CRIT 14-16)
        (any(h['position'] == 2 and h['type'] == 'Mktg::NewsletterHylet'
             for h in output['hylets']), 'CRIT', 'NewsletterHylet must be position=2'),
        (any(h['position'] == 2 and h.get('label') == 'Header'
             for h in output['hylets']), 'CRIT', 'Header hylet must be position=2'),
        (hb_obj is not None, 'CRIT', 'Outlook Hack Bottom hylet missing'),
        # HTML technique (WARN 17-20)
        ('bgcolor=' in t1, 'WARN', 'No bgcolor= in NL text1 — check table/td'),
        ('v:rect' not in t1, 'WARN', 'VML v:rect found — use table background-image instead'),
        (not ('background-image' in t1 and 'background=' in t1), 'WARN',
            'background= on td — use inner table background-image'),
        ('ralewayregular' in t1 or 'Open Sans' in t1 or 'Idlewild' in t1
         or 'Poppins' in t1 or 'Montserrat' in t1 or 'Helvetica' in t1
         or 'Lato' in t1 or 'Arial' in t1, 'WARN',
            'No font found in NL text1 — check style1'),
        # Content (INFO 21, CRIT 22-26)
        ('line-height:24PX' in t1 or 'line-height: 24PX' in t1, 'INFO',
            'CTA line-height:24PX not found — check if buttons present'),
        (len(output['hylets']) >= 3, 'CRIT', 'Must have at least 3 hylets'),
        (all((h.get('label') or '') not in ('', None) or
             h['type'] == 'Mktg::NewsletterHylet'
             for h in output['hylets']), 'CRIT', 'All hylets must have a non-empty label'),
        # hyblast schema (CRIT 24) — no old {type/value} schema
        (not any(
            h.get('hyblast') and
            ('"type"' in (h.get('hyblast') or '') or '"value"' in (h.get('hyblast') or ''))
            for h in output['hylets'] if h['type'] != 'Mktg::NewsletterHylet'
         ), 'CRIT', 'hyblast uses old schema — must not contain "type"/"value" keys'),
        # cta_btn must use btn_url_enabled (CRIT 25)
        (not any(
            h.get('hyblast') and '"cta_btn"' in (h.get('hyblast') or '') and
            '"link_url_enabled"' in (h.get('hyblast') or '')
            for h in output['hylets'] if h['type'] != 'Mktg::NewsletterHylet'
         ), 'CRIT', 'cta_btn must use btn_url_enabled/btn_text_enabled not link_url_enabled'),
        # CTA color (WARN 26)
        (not any(
            'hyly-edit="cta' in (h.get('text1') or '') and
            'color: black' in (h.get('text1') or '')
            for h in output['hylets'] if h['type'] != 'Mktg::NewsletterHylet'
         ), 'WARN', 'CTA anchor has color:black — verify intended CTA text color'),
    ]

    errors, warnings, infos, results = [], [], [], []
    for ok, level, msg in checks:
        results.append((ok, level, msg))
        if not ok:
            (errors if level == 'CRIT' else warnings if level == 'WARN' else infos).append(msg)

    return results, errors, warnings, infos


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 12 · PREVIEW HTML GENERATOR
# ══════════════════════════════════════════════════════════════════════════════

DEFAULT_PREVIEW_MACROS = {
    '{%first_name%}':                     'Friend',
    '{%email_url%}':                      '#',
    '{%email_name_encoded%}':             'preview',
    '{%unsubscribe_url%}':                '#unsubscribe',
    '{%suborg.font_family%}':             "'Open Sans', ralewayregular, Georgia, serif",
    '{%suborg.button_border_color%}':     '#BC9B5C',
    '{%suborg.button_background_color%}': '#BC9B5C',
    '{%suborg.button_font_color%}':       '#ffffff',
    '{%suborg.reply_to%}':                'noreply@example.com',
    '{%suborg.phone_formatted%}':         '(000) 000-0000',
    '{%suborg.phone%}':                   '0000000000',
    '{%suborg.email%}':                   'hello@example.com',
    '{%suborg.address%}':                 '123 Main St, City, State 00000',
}


def build_preview_html(json_path: str, out_html_path: str = None,
                       macro_overrides: dict = None) -> str:
    """Generate standalone browser-preview HTML from a Hyly export JSON."""
    with open(json_path) as f:
        out = json.load(f)

    nl    = next(h for h in out['hylets'] if h['type'] == 'Mktg::NewsletterHylet')
    shell = nl['text1']
    m_open    = re.search(r'<center id="container"[^>]*>', shell)
    idx_close = shell.rfind('</center>')
    if not m_open or idx_close == -1:
        raise ValueError('Cannot find <center id="container">...</center> in NL text1')

    stitched = '\n'.join(h.get('text1') or ''
                         for h in out['hylets'] if h['type'] != 'Mktg::NewsletterHylet')
    preview  = shell[:m_open.end()] + '\n' + stitched + '\n' + shell[idx_close:]

    macros = dict(DEFAULT_PREVIEW_MACROS)
    if macro_overrides:
        macros.update(macro_overrides)
    for k, v in macros.items():
        preview = preview.replace(k, v)
    preview = re.sub(r'\{%[^%]+%\}', '', preview)

    if out_html_path:
        os.makedirs(os.path.dirname(out_html_path) or '.', exist_ok=True)
        with open(out_html_path, 'w') as f:
            f.write(preview)
    return preview


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 13 · SAVE + REPORT
# ══════════════════════════════════════════════════════════════════════════════

def save_and_report(output: dict, name: str, out_dir: str, t0: float = None,
                    write_preview: bool = True, macro_overrides: dict = None):
    """Write JSON + preview HTML, run validator, print report."""
    if t0 is None:
        t0 = time.time()
    os.makedirs(out_dir, exist_ok=True)
    json_path = os.path.join(out_dir, f'{name}.json')
    html_path = os.path.join(out_dir, f'{name}.html')

    with open(json_path, 'w') as f:
        json.dump(output, f, ensure_ascii=False)

    if write_preview:
        try:
            build_preview_html(json_path, html_path, macro_overrides)
        except Exception as e:
            print(f'[preview] Failed: {e}', file=sys.stderr)
            html_path = None

    results, errors, warnings, infos = validate(output)

    print(f'\n{"="*60}')
    print(f'VALIDATION REPORT: {name}')
    print(f'{"="*60}')
    for ok, level, msg in results:
        icon = '✓' if ok else ('✗' if level == 'CRIT' else '⚠' if level == 'WARN' else 'ℹ')
        print(f'  {icon} [{level}] {msg}')

    if errors:
        print(f'\n✗ {len(errors)} CRITICAL error(s):')
        for e in errors:
            print(f'  → {e}')
    elif warnings:
        print(f'\n⚠ {len(warnings)} warning(s) — review before import')
    else:
        print(f'\n✓ All checks passed')

    sz  = os.path.getsize(json_path) // 1024
    sz2 = os.path.getsize(html_path) // 1024 if html_path and os.path.exists(html_path) else 0
    print(f'\n📦 Output files:')
    print(f'   JSON: {sz}KB → {json_path}')
    if html_path:
        print(f'   HTML: {sz2}KB → {html_path}')
    print(f'   Hylets: {len(output.get("hylets",[]))}')
    print(f'   Time: {time.time()-t0:.1f}s  |  LLM tokens: 0  |  API calls: 0')


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 14 · CLI
# ══════════════════════════════════════════════════════════════════════════════

def main():
    p   = argparse.ArgumentParser(description=f'Hyly Agent v{__version__}')
    sub = p.add_subparsers(dest='cmd')

    v = sub.add_parser('validate');  v.add_argument('path')
    pr= sub.add_parser('preview');   pr.add_argument('path'); pr.add_argument('--out', default=None)

    args = p.parse_args()
    if args.cmd == 'validate':
        with open(args.path) as f:
            out = json.load(f)
        name = os.path.splitext(os.path.basename(args.path))[0]
        results, errors, warnings, infos = validate(out)
        print(f'\nVALIDATION: {name}')
        for ok, level, msg in results:
            print(f'  {"✓" if ok else "✗"} [{level}] {msg}')
        print(f'\nTotal: {len(results)} checks · {len(errors)} CRIT · {len(warnings)} WARN')
        sys.exit(1 if errors else 0)
    elif args.cmd == 'preview':
        out_path = args.out or args.path.replace('.json', '_preview.html')
        build_preview_html(args.path, out_path)
        print(f'Preview written to {out_path}')
    else:
        print(f'Hyly Agent v{__version__}  |  Master: {DEFAULT_MASTER_PATH}')
        print('\nUsage:')
        print('  python3 hyly_agent_v8.py validate path/to/export.json')
        print('  python3 hyly_agent_v8.py preview  path/to/export.json [--out preview.html]')
        print('\nKey imports:')
        print('  clone, hyblast_from_master, make_custom_hylet')
        print('  normalise_static_slice, assemble_nl_text1, save_and_report')
        print('  build_splash_html, build_bfs_section, build_text_row')
        print('  build_image_row, build_cta_button_html')
        print('  EL_SPLASH, EL_BFS, EL_LEFT_RIGHT_IMAGES, ...')
        print('  STYLE3_DESIGN, STYLE3_CLONE_REPEAT, CONTENT_HYBLAST_POOL')


if __name__ == '__main__':
    main()
