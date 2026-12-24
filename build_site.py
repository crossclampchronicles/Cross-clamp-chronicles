#!/usr/bin/env python3
"""
Build the public Adult Cardiac Anesthesiology lecture site (index.html)
from curriculum.json.

Workflow to publish/update:
  1. Upload a lecture to YouTube.
  2. Paste the YouTube watch URL into the matching lecture's "youtube" field
     in curriculum.json  (or just ask Claude to do it by lecture name).
  3. Run:  python3 build_site.py
  4. Commit / push (GitHub Pages) and the lecture goes live.

A lecture becomes a clickable "Watch" link as soon as it has a youtube URL.
Everything else shows a status chip and is not clickable.

Design: warm "Ghibli" storybook palette (soft sky, rolling hills, golden light)
with gold accents.
"""

import json, html, datetime, pathlib

HERE = pathlib.Path(__file__).parent
DATA = json.load(open(HERE / "curriculum.json", encoding="utf-8"))

SITE_TITLE   = "Adult Cardiac Anesthesiology"
SITE_TAGLINE = "A cardiothoracic anesthesia lecture library, organized by the ABA Advanced Cardiac Anesthesiology content outline."
AUTHOR       = "John Bryant, MD"
DEPT         = ""
DIVISION     = "Division of Cardiothoracic Anesthesiology"
YOUTUBE_CHANNEL = ""   # <- paste your YouTube channel / playlist URL here when ready
CONTACT_EMAIL   = "crossclampchronicles@mail.com"

STATUS_CHIP = {
    "recorded":    ("Recorded · posting soon", "chip-soon"),
    "in_progress": ("In development",          "chip-dev"),
    "planned":     ("Coming soon",             "chip-plan"),
    "gap":         ("Coming soon",             "chip-plan"),
}

def esc(s): return html.escape(s, quote=True)

CC = DATA.get("critical_care", {"intro": "", "groups": []})
CC_SLUGS = {s for g in CC["groups"] for s in g["lectures"]}
TEE = DATA.get("tee", {"intro": "", "groups": []})
TEE_SLUGS = {s for g in TEE["groups"] for s in g["lectures"]}
RES = DATA.get("residency", {"intro": "", "years": []})
YEARS = RES["years"]
def year_slugs(y): return {s for g in y["groups"] for s in g["lectures"]}
def year_counts(y):
    sl = [s for g in y["groups"] for s in g["lectures"]]
    return len(sl), sum(1 for s in sl if (DATA["lectures"][s].get("youtube") or "").strip())

def lecture_link(slug, cross_tag=True):
    lec = DATA["lectures"][slug]
    title = esc(lec["title"])
    lecturer = lec.get("lecturer", "")
    by = f' <span class="by">{esc(lecturer)}</span>' if lecturer else ""
    yt = (lec.get("youtube") or "").strip()
    if yt:
        cc = ('<a class="chip chip-cc" href="critical_care.html" title="Also in the Critical Care library">'
              '+ Critical Care</a>') if (cross_tag and slug in CC_SLUGS) else ""
        cc += ('<a class="chip chip-tee" href="tee.html" title="Also in the TEE library">'
               '+ TEE</a>') if (cross_tag and slug in TEE_SLUGS) else ""
        return (f'<li class="lec live"><a href="{esc(yt)}" target="_blank" rel="noopener">'
                f'<span class="play" aria-hidden="true">▶</span>{title}</a>{by}'
                f'<span class="chip chip-live">Watch</span>{cc}</li>')
    label, cls = STATUS_CHIP.get(lec.get("status","planned"), STATUS_CHIP["planned"])
    return (f'<li class="lec"><span class="lectitle">{title}</span>{by}'
            f'<span class="chip {cls}">{label}</span></li>')

# ----- stats -----
lectures = DATA["lectures"]
n_sections   = len(DATA["sections"])
n_topics     = sum(len(s["items"]) for s in DATA["sections"])
n_recorded   = sum(1 for l in lectures.values() if l.get("status") == "recorded")
n_live       = sum(1 for l in lectures.values() if (l.get("youtube") or "").strip())
n_cc = sum(len(g["lectures"]) for g in CC["groups"])
n_cc_live = sum(1 for s in CC_SLUGS if (lectures[s].get("youtube") or "").strip())
n_tee = sum(len(g["lectures"]) for g in TEE["groups"])
n_tee_live = sum(1 for s in TEE_SLUGS if (lectures[s].get("youtube") or "").strip())

# ----- "Now Streaming" thumbnail gallery -----
THUMB_DIR = "thumbnails/"
# Newest first — most recently added lectures lead the gallery and the homepage strip.
# When you add a new video, move its slug to the top of this list.
GALLERY_ORDER = [
    # Dec 2026
    "Neoplastic_Cardiac_Tumors", "Tricuspid_Pulmonic_TEE", "Cardioversion_LAAO", "Mitral_Valve_Assessment_TEE",
    # Nov 2026
    "Pulmonic_Valve_TEE", "Ultrasound_Physics_TEE",
    # Sept 2026
    "Temporary_MCS",
    # latest batch
    "Temporary_Epicardial_Pacemakers", "Pain_Management", "Acute_Aortic_Syndromes",
    "Mitral_Valvular_Heart_Disease", "Management_AV_Pathology", "Endocarditis_Infiltrative",
    "Coagulation_Monitoring", "Neurophysiologic_Monitoring",
    # monitoring / echo / meds batch
    "Strain_Imaging", "Fluid_Responsiveness", "Advanced_Monitoring_Hypotension_Prediction",
    "Basic_Intraoperative_Monitoring", "Hemodynamic_Medications",
    "Perioperative_Medication_Management", "RHC_LHC_CO_Calculation",
    # original set
    "Cardiac_Imaging_CT_MRI", "Preop_Patient_Evaluation_Imaging", "Diastology_Restrictive",
    "Echo_RV_Function_PulmHTN", "Echo_LV_Function", "Hemodynamic_Calculations",
    "Cardiovascular_Physiology", "A_Foundations_of_Adult_Cardiac_Anesthesiology",
]
GALLERY_CSS = """<style>
.gallery{margin:6px 0 30px;}
.gallery .gh{font-family:var(--serif);font-weight:600;font-size:24px;color:#2a2722;margin:0 0 4px;}
.gallery .gsub{font-size:14px;color:var(--muted);margin:0 0 16px;}
.ggrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(232px,1fr));gap:18px;}
.gcard{display:block;text-decoration:none;color:inherit;border-radius:14px;overflow:hidden;
  background:var(--paper);border:1px solid var(--rule);box-shadow:0 6px 18px rgba(120,100,60,.10);
  transition:transform .15s ease, box-shadow .15s ease;}
.gcard:hover{transform:translateY(-3px);box-shadow:0 12px 26px rgba(120,100,60,.20);}
.gthumb{position:relative;aspect-ratio:16/9;overflow:hidden;background:#e9e2d2;}
.gthumb img{width:100%;height:100%;object-fit:cover;display:block;}
.gplay{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:52px;height:52px;
  border-radius:50%;background:rgba(192,57,43,.92);color:#fff;display:flex;align-items:center;
  justify-content:center;font-size:21px;box-shadow:0 2px 12px rgba(0,0,0,.32);}
.gmeta{padding:11px 13px 14px;}
.gtitle{display:block;font-weight:700;font-size:14.5px;line-height:1.3;color:#2a2722;}
.gby{display:block;font-size:12px;color:var(--muted);margin-top:3px;}
.gmore{display:inline-block;margin-top:18px;font-weight:700;color:var(--gold-deep);text-decoration:none;}
.gmore:hover{text-decoration:underline;}
</style>"""

def gallery_html(limit=None, heading="Now Streaming",
                 sub="Lectures available to watch now — tap a card to play on YouTube.",
                 more_link=None, only=None, more_label="Browse the full library"):
    order = GALLERY_ORDER + [k for k in lectures if k not in GALLERY_ORDER]
    if only is not None: order = [k for k in order if k in only]
    seen, cards = set(), []
    for slug in order:
        lec = lectures.get(slug)
        if not lec or slug in seen: continue
        yt = (lec.get("youtube") or "").strip(); th = (lec.get("thumbnail") or "").strip()
        if not (yt and th): continue
        seen.add(slug)
        by = f'<span class="gby">{esc(lec.get("lecturer",""))}</span>' if lec.get("lecturer") else ""
        cards.append(
            f'<a class="gcard" href="{esc(yt)}" target="_blank" rel="noopener">'
            f'<div class="gthumb"><img src="{THUMB_DIR}{esc(th)}" alt="{esc(lec["title"])}" loading="lazy">'
            f'<span class="gplay" aria-hidden="true">&#9654;</span></div>'
            f'<div class="gmeta"><span class="gtitle">{esc(lec["title"])}</span>{by}</div></a>')
        if limit and len(cards) >= limit: break
    if not cards: return ""
    more = f'<a class="gmore" href="{more_link}">{esc(more_label)} &rarr;</a>' if more_link else ""
    return (GALLERY_CSS +
            f'<section class="gallery"><h2 class="gh">{esc(heading)}</h2>'
            f'<p class="gsub">{esc(sub)}</p>'
            f'<div class="ggrid">{"".join(cards)}</div>{more}</section>')

# ----- sections html -----
sections_html = []
for i, sec in enumerate(DATA["sections"]):
    items_html = []
    for it in sec["items"]:
        detail = f'<p class="detail">{esc(it["detail"])}</p>' if it.get("detail") else ""
        lecs = "".join(lecture_link(s) for s in it["lectures"])
        lecs_html = f'<ul class="lectures">{lecs}</ul>' if lecs else ""
        items_html.append(
            f'<div class="item">'
            f'<p class="item-title"><span class="code">{esc(it["code"])}</span>{esc(it["label"])}</p>'
            f'{detail}{lecs_html}</div>'
        )
    sections_html.append(
        f'<section class="aba tint-{i%6}" id="sec-{sec["letter"]}" data-letter="{sec["letter"]}">'
        f'<h2><span class="letter">{sec["letter"]}</span>{esc(sec["title"])}</h2>'
        f'<p class="section-meta">{esc(sec["meta"])}</p>'
        f'<div class="items">{"".join(items_html)}</div></section>'
    )

nav = "".join(f'<a href="#sec-{s["letter"]}">{s["letter"]}</a>' for s in DATA["sections"])

yt_btn = (f'<a class="btn btn-yt" href="{esc(YOUTUBE_CHANNEL)}" target="_blank" rel="noopener">'
          f'<span class="yt-i">▶</span> Watch on YouTube</a>' if YOUTUBE_CHANNEL else "")

today = datetime.date.today().strftime("%B %Y")
year  = datetime.date.today().year

# ----- a wall of bookshelves (deterministic, no deps) -----
# Plain spine colours + a darker set for the lettered "history" books.
_SPINE = ["#b56b5a", "#6fae9f", "#d9b53e", "#3a4a6b", "#c98a3e", "#7a9b6e", "#a85d6e", "#cfc3a0", "#8a6fae"]
_W = [9, 7, 10, 8, 6, 9, 8, 11, 7]
_T = [0, 3, 1, 4, 0, 2, 1, 0, 3]
_DARK = ["#7a3b34", "#2f4a6b", "#3d6b53", "#5e4a82", "#8a5a2a", "#4d6b75", "#7a4a52"]
# Landmark names in the history of cardiac surgery & anesthesia
# (drawn from the "Milestones in Cardiac Surgery" series + foundational era).
HISTORY = [
    # foundational era
    "GIBBON", "LILLEHEI", "BIGELOW", "KIRKLIN", "HARKEN", "HUFNAGEL",
    "BLALOCK", "TAUSSIG", "GROSS", "SOUTTAR", "CARREL", "GUTHRIE",
    # coronary & structural
    "SONES", "GRÜNTZIG", "DOTTER", "VINEBERG", "BECK", "FAVALORO",
    "JOHNSON", "LOOP",
    # valves, transplant & MCS
    "STARR", "EDWARDS", "ROSS", "SHUMWAY", "BARNARD", "DeBAKEY",
    "COOLEY", "LIOTTA", "KARP",
    # anesthesia pioneers
    "KAPLAN", "WYNANDS", "LELL", "SWAN", "GANZ",
    # ideas & milestones
    "ETHER", "C P B", "T E E", "SCA '78",
]

def _spine(x, top, base, w, fill, idx):
    tilt = f' transform="rotate(-6 {x:.1f} {base:.1f})"' if idx % 7 == 3 else ""
    return (f'<rect x="{x:.1f}" y="{top:.1f}" width="{w}" height="{base-top:.1f}" rx="1.4" '
            f'fill="{fill}" stroke="#0000001f" stroke-width="0.6"{tilt}/>')

def build_library_wall(x, y, w, h):
    parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#9c6f44" stroke="#6f4e2c" stroke-width="2.5"/>',
             f'<rect x="{x+4}" y="{y+4}" width="{w-8}" height="{h-8}" fill="#7d5631"/>']
    mid = y + h/2
    shelves = [(y + 7, mid - 3), (mid + 3, y + h - 7)]
    ti = bi = 0
    for top0, base in shelves:
        xc = x + 9
        while xc < x + w - 12:
            if bi % 2 == 0 and ti < len(HISTORY):
                bw, fill, topv = 16, _DARK[ti % len(_DARK)], top0 + 2
                parts.append(_spine(xc, topv, base, bw, fill, bi))
                cx, cy = xc + bw / 2, (topv + base) / 2
                parts.append(f'<text x="{cx:.1f}" y="{cy:.1f}" transform="rotate(-90 {cx:.1f} {cy:.1f})" '
                             f'text-anchor="middle" dominant-baseline="middle" font-family="Nunito Sans, sans-serif" '
                             f'font-size="5.4" letter-spacing="-0.2" fill="#f3ead2">{HISTORY[ti]}</text>')
                ti += 1
            else:
                bw, fill, topv = _W[bi % len(_W)], _SPINE[bi % len(_SPINE)], top0 + _T[bi % len(_T)]
                parts.append(_spine(xc, topv, base, bw, fill, bi))
            xc += bw + 1.8
            bi += 1
        parts.append(f'<rect x="{x+4}" y="{base:.1f}" width="{w-8}" height="4" fill="#9c6f44"/>')
    return "<g>" + "".join(parts) + "</g>"

BOOKS = build_library_wall(20, 262, 1160, 100)

# ----- hand-drawn hero scene (inline SVG, no dependencies) -----
SCENE = '''
<svg class="scene" viewBox="0 0 1200 460" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
  <defs>
    <radialGradient id="sun" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fff6d8"/><stop offset="55%" stop-color="#f3d98a"/>
      <stop offset="100%" stop-color="#f3d98a" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="back" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#bcd9a6"/><stop offset="100%" stop-color="#a9cf9b"/>
    </linearGradient>
    <linearGradient id="field" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ecd591"/><stop offset="100%" stop-color="#e3c878"/>
    </linearGradient>
    <linearGradient id="front" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#7fb583"/><stop offset="100%" stop-color="#5e9d70"/>
    </linearGradient>
    <linearGradient id="scrim" x1="0" y1="0" x2="580" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#fffdf6" stop-opacity="0.92"/>
      <stop offset="0.62" stop-color="#fffdf6" stop-opacity="0.5"/>
      <stop offset="1" stop-color="#fffdf6" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <!-- sun glow + disc -->
  <circle cx="985" cy="120" r="135" fill="url(#sun)"/>
  <circle cx="985" cy="120" r="60" fill="#fbeec0"/>
  <!-- birds -->
  <g stroke="#6c6357" stroke-width="2.4" fill="none" stroke-linecap="round" opacity="0.55">
    <path d="M150 95 q12 -11 24 0 q12 -11 24 0"/>
    <path d="M232 124 q9 -8 18 0 q9 -8 18 0"/>
  </g>
  <!-- drifting clouds -->
  <g class="cloud c1" fill="#ffffff" opacity="0.92">
    <ellipse cx="320" cy="120" rx="70" ry="30"/><ellipse cx="370" cy="105" rx="55" ry="34"/>
    <ellipse cx="265" cy="128" rx="48" ry="24"/>
  </g>
  <g class="cloud c2" fill="#ffffff" opacity="0.8">
    <ellipse cx="720" cy="80" rx="60" ry="26"/><ellipse cx="760" cy="68" rx="44" ry="28"/>
    <ellipse cx="678" cy="86" rx="40" ry="20"/>
  </g>
  <g class="cloud c3" fill="#ffffff" opacity="0.85">
    <ellipse cx="540" cy="170" rx="52" ry="22"/><ellipse cx="575" cy="160" rx="38" ry="24"/>
  </g>
  <!-- library wall behind the pond -->
  <!--BOOKS-->
  <!-- soft scrim keeps the heading legible over the shelves -->
  <rect x="0" y="0" width="580" height="392" fill="url(#scrim)"/>
  <!-- pond -->
  <path fill="#a9d6dd" d="M0,358 C300,350 600,360 900,355 C1030,353 1120,360 1200,354 L1200,460 L0,460 Z"/>
  <path fill="#c2e4e8" opacity="0.55" d="M0,358 C300,350 600,360 900,355 C1030,353 1120,360 1200,354 L1200,374 C900,380 300,372 0,376 Z"/>
  <g stroke="#8cc3cc" stroke-width="2" fill="none" stroke-linecap="round" opacity="0.65">
    <path d="M150,406 q18 -6 36 0"/><path d="M280,432 q22 -6 44 0"/>
    <path d="M985,402 q18 -6 36 0"/><path d="M860,434 q22 -6 44 0"/>
  </g>

  <!-- ===== the Commodore rowing his boat (TEE-probe oar) ===== -->
  <g class="boat-rock">
    <!-- boat shadow on the water -->
    <ellipse cx="646" cy="404" rx="158" ry="13" fill="#5fa0ac" opacity="0.35"/>

    <!-- hull (back) -->
    <path d="M505,346 C512,392 560,402 645,402 C730,402 778,392 785,346 C748,360 542,360 505,346 Z" fill="#a9794e" stroke="#7d5631" stroke-width="2"/>
    <ellipse cx="645" cy="346" rx="142" ry="15" fill="#8a5e38"/>

    <!-- ===== seated Commodore (upper body) ===== -->
    <g transform="translate(588,232) scale(0.92)">
      <!-- neck -->
      <rect x="56" y="56" width="13" height="34" rx="4" fill="#f0c9a8"/>
      <!-- JACKET torso -->
      <path d="M37,86 q25 -9 50 0 l6 44 q-31 12 -62 0 z" fill="#181a22"/>
      <!-- white cravat -->
      <path d="M53,80 L62,98 L71,80 q-9 -4 -18 0 z" fill="#f3efe6"/>
      <!-- hussar gold braids -->
      <g stroke="#d9b53e" stroke-width="2.4" stroke-linecap="round">
        <line x1="49" y1="94" x2="75" y2="94"/><line x1="50" y1="102" x2="74" y2="102"/>
        <line x1="51" y1="110" x2="73" y2="110"/>
      </g>
      <g fill="#e6c558">
        <circle cx="48" cy="94" r="1.9"/><circle cx="76" cy="94" r="1.9"/>
        <circle cx="49" cy="102" r="1.9"/><circle cx="75" cy="102" r="1.9"/>
        <circle cx="50" cy="110" r="1.9"/><circle cx="74" cy="110" r="1.9"/>
      </g>
      <!-- epaulettes -->
      <ellipse cx="35" cy="86" rx="9" ry="5" fill="#d9b53e"/>
      <ellipse cx="89" cy="86" rx="9" ry="5" fill="#d9b53e"/>

      <!-- rowing arms + TEE-probe oar -->
      <g class="row">
        <path d="M38,90 C55,95 76,106 92,118 l-5 9 C72,118 52,108 35,103 Z" fill="#181a22"/>
        <path d="M86,90 C90,100 96,112 99,121 l-9 3 C86,114 80,103 77,96 Z" fill="#181a22"/>
        <circle cx="90" cy="121" r="5.5" fill="#f0c9a8"/>
        <circle cx="98" cy="121" r="5" fill="#f0c9a8"/>
        <!-- TEE probe: slim grey handle body -->
        <g transform="rotate(36 95 120)">
          <ellipse cx="95" cy="114" rx="6" ry="14" fill="#d7d8d1" stroke="#a3a49b" stroke-width="0.8"/>
          <circle cx="95" cy="108" r="2.6" fill="#bdbeb6"/>
          <rect x="91.5" y="100" width="7" height="5" rx="2" fill="#cacbc3"/>
        </g>
        <!-- long flexible black cable = oar shaft, over the gunwale into the water -->
        <path d="M101,126 C140,150 205,148 250,196" fill="none" stroke="#1c1d22" stroke-width="3.8" stroke-linecap="round"/>
        <path d="M101,126 C140,150 205,148 250,196" fill="none" stroke="#41434a" stroke-width="1.3" stroke-linecap="round" opacity="0.5"/>
        <!-- transducer tip (blade) dipping in -->
        <ellipse cx="252" cy="200" rx="5" ry="8" fill="#26282d" transform="rotate(30 252 200)"/>
        <ellipse cx="250" cy="205" rx="11" ry="3.2" fill="none" stroke="#bfe2e7" stroke-width="1.6" opacity="0.85"/>
      </g>

      <!-- HEAD: strong jaw -->
      <path d="M43,44 q0 -16 19 -16 q19 0 19 16 l0 12 q0 13 -19 19 q-19 -6 -19 -19 z" fill="#f3d2b3"/>
      <path d="M43,44 q0 -17 19 -17 q19 0 19 17 q-6 -7 -19 -7 q-13 0 -19 7 z" fill="#15151a"/>
      <rect x="42" y="44" width="4" height="15" rx="2" fill="#15151a"/>
      <rect x="78" y="44" width="4" height="15" rx="2" fill="#15151a"/>
      <path d="M49,45 l8 2" stroke="#15151a" stroke-width="2" stroke-linecap="round"/>
      <path d="M75,45 l-8 2" stroke="#15151a" stroke-width="2" stroke-linecap="round"/>
      <circle cx="54" cy="50" r="2.4" fill="#2a2018"/><circle cx="70" cy="50" r="2.4" fill="#2a2018"/>
      <path d="M62,52 l-2 7 l3 1" stroke="#cda584" stroke-width="1.3" fill="none" stroke-linecap="round"/>
      <path d="M55,64 q7 5 14 -1" stroke="#9c5f44" stroke-width="2" fill="none" stroke-linecap="round"/>
      <!-- BICORNE hat with gold trim + V -->
      <path d="M29,30 C33,7 48,5 62,12 C76,5 91,7 95,30 C80,41 70,41 62,41 C54,41 44,41 29,30 Z" fill="#15151a"/>
      <path d="M31,30 C36,11 48,9 62,16 C76,9 88,11 93,30" stroke="#d9b53e" stroke-width="2.4" fill="none"/>
      <path d="M55,17 L62,33 L69,17" stroke="#e6c558" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    </g>

    <!-- hull front rim (over the lap) -->
    <path d="M505,346 C545,366 745,366 785,346 C748,374 542,374 505,346 Z" fill="#b9885c" stroke="#7d5631" stroke-width="1.5"/>
    <path d="M514,349 C550,366 740,366 776,349" fill="none" stroke="#caa074" stroke-width="2"/>
  </g>
</svg>
'''

SCENE = SCENE.replace("<!--BOOKS-->", BOOKS)

CSS = """
  :root {{
    --sky-top:#cfe7ee; --sky-mid:#e6eede; --cream:#faf3e2; --paper:#fffdf6;
    --ink:#33302a; --muted:#867c6d; --rule:#ece4d3;
    --gold:#c9a227; --gold-deep:#a07f17; --gold-soft:#f2e7c2;
    --live:#3c8a5b; --live-bg:#e5f2e4;
    --soon:#5a86b0; --soon-bg:#e9f1f8;
    --dev:#b48319; --dev-bg:#faf0d6;
    --plan:#9a9082; --plan-bg:#efe9dd;
    --serif:"Fraunces", Georgia, "Iowan Old Style", serif;
    --sans:"Nunito Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  }}
  *{{box-sizing:border-box;}}
  html{{scroll-behavior:smooth;}}
  body{{margin:0;color:var(--ink);font-family:var(--sans);line-height:1.6;
    background:
      radial-gradient(1200px 500px at 85% -10%, #fbf1cf 0%, rgba(251,241,207,0) 60%),
      radial-gradient(900px 500px at 0% 20%, #e7f0e0 0%, rgba(231,240,224,0) 55%),
      var(--cream);}}
  a{{color:inherit;}}
  .wrap{{max-width:1020px;margin:0 auto;background:var(--paper);
    box-shadow:0 0 60px rgba(120,100,60,.08);min-height:100vh;}}

  /* ---------- hero ---------- */
  .hero{{position:relative;overflow:hidden;
    background:linear-gradient(180deg,var(--sky-top) 0%,#dcebe0 48%,var(--sky-mid) 100%);}}
  .scene{{position:absolute;inset:0;width:100%;height:100%;display:block;}}
  .hero-scene{{position:relative;height:250px;overflow:hidden;}}
  .cloud{{animation:drift 90s linear infinite;}}
  .c2{{animation-duration:120s;}} .c3{{animation-duration:75s;}}
  @keyframes drift{{from{{transform:translateX(-220px);}} to{{transform:translateX(1320px);}}}}
  .hero-content{{position:relative;z-index:2;padding:46px 48px 22px;}}
  .crest{{display:inline-flex;align-items:center;gap:10px;margin-bottom:18px;}}
  .crest .anchor{{width:30px;height:30px;color:var(--gold-deep);}}
  .crest .crest-txt{{font-family:var(--sans);font-weight:700;font-size:12px;letter-spacing:1.5px;
    text-transform:uppercase;color:#6a5c3a;line-height:1.25;}}
  .crest .crest-txt small{{display:block;font-weight:600;letter-spacing:.5px;
    text-transform:none;color:#7d7058;font-size:11.5px;}}
  .hero h1{{font-family:var(--serif);font-weight:600;font-size:clamp(32px,5vw,50px);
    line-height:1.04;margin:6px 0 14px;color:#2a2722;letter-spacing:-.5px;max-width:15ch;}}
  .hero h1 .accent{{color:var(--gold-deep);}}
  .tagline{{font-size:17px;max-width:600px;color:#4f4a40;margin:0 0 22px;}}
  .byline{{font-size:14px;color:#5d5648;margin:0 0 26px;}}
  .byline strong{{font-weight:700;}}
  .btns{{display:flex;flex-wrap:wrap;gap:12px;}}
  .btn{{display:inline-flex;align-items:center;gap:7px;padding:12px 22px;border-radius:30px;
    font-size:14.5px;font-weight:700;text-decoration:none;border:1.5px solid transparent;
    box-shadow:0 4px 14px rgba(120,95,30,.14);transition:transform .15s ease;}}
  .btn:hover{{transform:translateY(-2px);}}
  .btn-primary{{background:var(--gold);color:#3a2f10;border-color:var(--gold-deep);}}
  .btn-yt{{background:#fffdf6;color:var(--gold-deep);border-color:var(--gold-soft);}}
  .btn-yt .yt-i{{color:#c0392b;}}
  .hero h1,.hero .tagline,.hero .byline,.crest .crest-txt{{text-shadow:0 1px 8px rgba(255,253,246,.85),0 0 2px rgba(255,253,246,.7);}}

  /* ---------- stats ---------- */
  .stats{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;
    margin:26px 36px 4px;position:relative;z-index:3;}}
  .stat{{background:var(--paper);border:1px solid var(--rule);border-radius:18px;
    padding:18px 14px;text-align:center;box-shadow:0 8px 24px rgba(120,100,60,.10);}}
  .stat .n{{font-family:var(--serif);font-size:30px;font-weight:600;color:var(--gold-deep);display:block;}}
  .stat .l{{font-size:11px;text-transform:uppercase;letter-spacing:1px;color:var(--muted);}}

  .body{{padding:34px 48px 60px;}}
  .welcome{{font-family:var(--serif);font-size:18px;font-style:italic;color:#5b5446;
    border-left:3px solid var(--gold-soft);padding:2px 0 2px 18px;margin:8px 0 30px;max-width:720px;}}

  /* ---------- toolbar ---------- */
  .toolbar{{position:sticky;top:0;z-index:6;background:rgba(255,253,246,.94);
    backdrop-filter:blur(6px);display:flex;flex-wrap:wrap;gap:14px;align-items:center;
    padding:14px 0;margin-bottom:6px;border-bottom:1px solid var(--rule);}}
  .toolbar input[type=search]{{flex:1;min-width:200px;padding:11px 16px;border:1px solid var(--rule);
    border-radius:24px;font:inherit;background:#fffdf6;}}
  .toolbar input[type=search]:focus{{outline:none;border-color:var(--gold);box-shadow:0 0 0 3px var(--gold-soft);}}
  .toolbar label{{font-size:13px;color:var(--muted);cursor:pointer;user-select:none;display:flex;align-items:center;gap:7px;}}
  .secnav{{display:flex;flex-wrap:wrap;gap:6px;margin:16px 0 30px;}}
  .secnav a{{width:34px;height:34px;display:flex;align-items:center;justify-content:center;
    border:1px solid var(--rule);border-radius:50%;text-decoration:none;font-weight:700;font-size:13px;
    color:var(--gold-deep);background:#fffdf6;transition:.15s;}}
  .secnav a:hover{{background:var(--gold);color:#fff;border-color:var(--gold);transform:translateY(-2px);}}

  /* ---------- sections ---------- */
  section.aba{{border-radius:20px;padding:24px 26px;margin-bottom:22px;scroll-margin-top:74px;
    border:1px solid var(--rule);}}
  .tint-0{{background:#fbf7ec;}} .tint-1{{background:#f3f6ec;}} .tint-2{{background:#eef5f3;}}
  .tint-3{{background:#f8f2ec;}} .tint-4{{background:#f1f4f0;}} .tint-5{{background:#f7f4ea;}}
  section.aba>h2{{font-family:var(--serif);font-weight:600;font-size:23px;margin:0 0 4px;
    display:flex;align-items:center;gap:14px;color:#2f2b24;}}
  section.aba>h2 .letter{{flex:none;width:40px;height:40px;border-radius:50%;background:var(--gold);
    color:#fff;display:flex;align-items:center;justify-content:center;font-size:20px;
    box-shadow:0 3px 8px rgba(160,127,23,.3);}}
  .section-meta{{color:var(--muted);font-size:13.5px;font-style:italic;margin:0 0 16px 54px;}}
  .items{{display:block;}}
  .item{{background:rgba(255,255,255,.6);border-radius:12px;padding:12px 16px;margin-bottom:9px;
    border:1px solid rgba(236,228,211,.7);}}
  .item-title{{font-weight:700;font-size:15px;margin:0;color:#3a352c;}}
  .item-title .code{{color:var(--gold-deep);font-weight:700;margin-right:9px;
    font-family:ui-monospace,Menlo,monospace;font-size:12px;background:var(--gold-soft);
    padding:1px 7px;border-radius:6px;}}
  .detail{{color:#6f685b;font-size:13px;font-style:italic;margin:4px 0 0;}}
  .lectures{{list-style:none;margin:10px 0 0;padding:0;}}
  .lec{{display:flex;align-items:center;gap:9px;flex-wrap:wrap;padding:5px 0;font-size:14.5px;}}
  .lec a{{text-decoration:none;font-weight:700;color:var(--gold-deep);
    border-bottom:1.5px solid transparent;}}
  .lec a:hover{{border-bottom-color:var(--gold);}}
  .lec .play{{color:var(--live);margin-right:6px;font-size:11px;}}
  .lec .by{{color:var(--muted);font-size:12.5px;}}
  .lec .by:before{{content:"· ";}}
  .lectitle{{color:#4a443a;}}
  .chip{{font-size:10px;text-transform:uppercase;letter-spacing:.7px;font-weight:700;
    padding:3px 10px;border-radius:20px;white-space:nowrap;}}
  .chip-live{{color:var(--live);background:var(--live-bg);}}
  .chip-soon{{color:var(--soon);background:var(--soon-bg);}}
  .chip-dev{{color:var(--dev);background:var(--dev-bg);}}
  .chip-plan{{color:var(--plan);background:var(--plan-bg);}}
  a.chip-cc{{color:#9a3b3b;background:#f8e4e1;text-decoration:none;border-bottom:none;font-weight:700;}}
  a.chip-cc:hover{{background:#f1d0cb;border-bottom:none;}}
  a.chip-tee{{color:#2f5d8a;background:#e2ecf6;text-decoration:none;border-bottom:none;font-weight:700;}}
  a.chip-tee:hover{{background:#cfdff0;border-bottom:none;}}

  body.live-only .lec:not(.live){{display:none;}}
  body.live-only .item:not(:has(.lec.live)){{display:none;}}
  body.live-only section.aba:not(:has(.lec.live)){{display:none;}}

  /* ---------- footer ---------- */
  footer{{position:relative;margin-top:10px;padding:70px 48px 46px;color:#5d5648;font-size:13px;
    background:linear-gradient(180deg,#fffdf6 0%,#eef3e8 100%);}}
  footer .hills{{position:absolute;top:0;left:0;width:100%;height:60px;display:block;}}
  footer a{{color:var(--gold-deep);font-weight:700;}}
  footer .disclaimer{{margin-top:12px;font-style:italic;color:#7d7568;font-size:12px;}}

  /* the Commodore in his boat */
  .boat-rock{{animation:rock 6s ease-in-out infinite;transform-box:fill-box;transform-origin:center bottom;}}
  @keyframes rock{{0%,100%{{transform:translateY(0) rotate(-1.4deg);}}50%{{transform:translateY(-3px) rotate(1.4deg);}}}}
  .row{{animation:row 3.2s ease-in-out infinite;transform-box:fill-box;transform-origin:left top;}}
  @keyframes row{{0%,100%{{transform:rotate(-3deg);}}50%{{transform:rotate(3deg);}}}}

  @media (prefers-reduced-motion: reduce){{ .cloud,.boat-rock,.row{{animation:none;}} }}
  @media (max-width:680px){{
    .hero-content{{padding:40px 22px 130px;}}
    .stats{{grid-template-columns:repeat(2,1fr);margin:22px 18px 0;}}
    .body{{padding:26px 18px 50px;}} footer{{padding:60px 20px 40px;}}
    section.aba{{padding:18px 16px;}} .section-meta{{margin-left:0;}}
  }}
"""
CSS = CSS.replace("{{", "{").replace("}}", "}") + """
  /* ---------- top nav ---------- */
  .topnav{position:sticky;top:0;z-index:30;display:flex;align-items:center;gap:10px;
    padding:11px 20px;background:rgba(255,253,246,.93);backdrop-filter:blur(8px);
    border-bottom:1px solid var(--rule);}
  .topnav .brand{display:flex;align-items:center;gap:9px;font-family:var(--serif);
    font-weight:600;font-size:17px;color:#2f2b24;text-decoration:none;}
  .topnav .brand .anchor{width:21px;height:21px;color:var(--gold-deep);}
  .topnav .links{margin-left:auto;display:flex;gap:1px;flex-wrap:wrap;justify-content:flex-end;}
  .topnav .links a{padding:7px 8px;border-radius:20px;text-decoration:none;font-size:13px;white-space:nowrap;
    font-weight:700;color:#5d5648;}
  .topnav .links a:hover{background:var(--gold-soft);color:var(--gold-deep);}
  .topnav .links a.active{background:var(--gold);color:#3a2f10;}

  /* ---------- slim banner ---------- */
  .banner{position:relative;overflow:hidden;height:232px;
    background:linear-gradient(180deg,var(--sky-top) 0%,#dcebe0 55%,var(--sky-mid) 100%);}
  .banner .banner-in{position:relative;z-index:2;padding:26px 48px;max-width:470px;}
  .banner h1{font-family:var(--serif);font-weight:600;font-size:clamp(22px,3.3vw,30px);margin:0;
    line-height:1.08;color:#2a2722;text-shadow:0 1px 9px rgba(255,253,246,.95),0 0 3px rgba(255,253,246,.85);}
  .banner .sub{margin:8px 0 0;color:#4a443a;font-size:14.5px;max-width:34ch;
    text-shadow:0 1px 7px rgba(255,253,246,.95),0 0 3px rgba(255,253,246,.8);}

  /* ---------- doorways (landing) ---------- */
  .doors{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:20px;margin:6px 0 8px;}
  .door{display:block;text-decoration:none;border-radius:20px;overflow:hidden;border:1px solid var(--rule);
    background:var(--paper);box-shadow:0 10px 26px rgba(120,100,60,.10);transition:transform .15s,box-shadow .15s;}
  .door:hover{transform:translateY(-4px);box-shadow:0 16px 34px rgba(120,100,60,.16);}
  .door .art{height:118px;display:flex;align-items:center;justify-content:center;}
  .door.lib .art{background:linear-gradient(160deg,#efe2bd,#e3c878);}
  .door.pod .art{background:linear-gradient(160deg,#cfe7ee,#a9d6dd);}
  .door.cc .art{background:linear-gradient(160deg,#f6ddd6,#e9b3a8);}
  .door.tee .art{background:linear-gradient(160deg,#e3edf7,#b9cfe6);}
  .cc-intro{display:flex;align-items:center;gap:18px;background:linear-gradient(160deg,#fbefe9,#f4dcd4);
    border:1px solid var(--rule);border-radius:18px;padding:14px 20px;margin:6px 0 22px;}
  .cc-intro svg{flex:none;width:64px;height:64px;}
  .cc-intro p{margin:0;font-family:var(--serif);font-style:italic;color:#4a443a;font-size:16px;}
  .tee-intro{background:linear-gradient(160deg,#eef4fa,#d9e6f3);}
  .ca-intro{background:linear-gradient(160deg,#f7f2e4,#ece0bf);}
  .tracks-wrap{margin:24px 0 8px;}
  .tracks-h{font-family:var(--serif);font-weight:600;font-size:24px;color:#2a2722;margin:0 0 4px;}
  .tracks-sub{font-size:14px;color:var(--muted);margin:0 0 14px;}
  .tracks{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;}
  .track{display:flex;align-items:center;gap:14px;padding:14px 16px;border-radius:16px;text-decoration:none;color:inherit;
    background:linear-gradient(160deg,#fbf7ec,#efe4c6);border:1px solid var(--rule);transition:transform .15s ease, box-shadow .15s ease;}
  .track:hover{transform:translateY(-3px);box-shadow:0 12px 26px rgba(120,100,60,.16);}
  .track .ticon svg{width:52px;height:52px;display:block;}
  .track .ttxt{display:flex;flex-direction:column;gap:2px;}
  .track .ttxt b{font-family:var(--serif);font-weight:600;font-size:20px;color:#2f2b24;}
  .track .ttxt span{font-size:13.5px;color:#5d5648;}
  .track .ttxt em{font-style:normal;font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:1px;margin-top:3px;}
  .door .art svg{height:72px;width:72px;}
  .door .txt{padding:18px 20px 20px;}
  .door .txt h3{font-family:var(--serif);font-weight:600;font-size:21px;margin:0 0 6px;color:#2f2b24;}
  .door .txt p{margin:0 0 10px;color:#5d5648;font-size:14px;}
  .door .go{font-weight:700;color:var(--gold-deep);font-size:14px;}
  .door .meta{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:1px;margin-top:5px;}

  /* ---------- chronicles ---------- */
  .mascot-wrap{display:flex;align-items:center;gap:18px;background:linear-gradient(160deg,#eef5f3,#dcecef);
    border:1px solid var(--rule);border-radius:18px;padding:14px 20px;margin:6px 0 22px;}
  .mascot-wrap .mascot-mic{flex:none;width:88px;height:auto;}
  .mascot-wrap .mtext{font-family:var(--serif);font-style:italic;color:#4a443a;font-size:16px;}
  .subscribe{display:flex;gap:10px;flex-wrap:wrap;margin:0 0 24px;}
  .subscribe a{display:inline-flex;align-items:center;gap:7px;padding:9px 16px;border-radius:22px;
    border:1px solid var(--rule);background:#fffdf6;text-decoration:none;font-weight:700;font-size:13px;color:#5d5648;}
  .subscribe a:hover{border-color:var(--gold);color:var(--gold-deep);}
  .player{margin:4px 0 24px;}
  .player iframe{display:block;}
  .ep-player{margin:6px 0 12px;}
  .ep-cover{display:block;width:100%;max-width:260px;height:auto;border-radius:14px;margin:4px 0 14px;}
  .episode{display:flex;gap:16px;border:1px solid var(--rule);border-radius:16px;
    background:rgba(255,255,255,.7);padding:18px 20px;margin-bottom:16px;}
  .episode .badge2{flex:none;width:54px;height:54px;border-radius:14px;display:flex;flex-direction:column;
    align-items:center;justify-content:center;background:var(--gold-soft);color:var(--gold-deep);}
  .episode .badge2 .k{font-size:8.5px;text-transform:uppercase;letter-spacing:1px;}
  .episode .badge2 .v{font-family:var(--serif);font-weight:600;font-size:18px;line-height:1;}
  .episode .ebody{flex:1;min-width:0;}
  .episode h3{font-family:var(--serif);font-weight:600;font-size:18.5px;margin:0 0 3px;color:#2f2b24;}
  .episode .when{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:1px;margin:0 0 8px;}
  .episode p.sum{margin:0 0 12px;color:#4f4a40;font-size:14.5px;}
  .episode .acts{display:flex;gap:8px;flex-wrap:wrap;align-items:center;}
  .episode .acts a{display:inline-flex;align-items:center;gap:6px;padding:8px 14px;border-radius:20px;
    font-size:13px;font-weight:700;text-decoration:none;}
  .act-listen{background:var(--live-bg);color:var(--live);}
  .act-watch{background:#fde9e7;color:#c0392b;}
  .act-read{background:var(--soon-bg);color:var(--soon);}
  .act-apple{background:#efe3fb;color:#7b3fb3;}
  .act-spotify{background:#e3f7ea;color:#1a8f45;}
  .act-amazon{background:#e3f1fb;color:#14628f;}
  .act-iheart{background:#fde7ec;color:#c6002b;}
  .act-deezer{background:#efe8fb;color:#5b2bb5;}
  .episode h3 a{color:#2f2b24;text-decoration:none;}
  .episode h3 a:hover{color:var(--gold-deep);}
  .soon-tag{font-size:10px;text-transform:uppercase;letter-spacing:1px;font-weight:700;
    padding:4px 11px;border-radius:20px;background:var(--dev-bg);color:var(--dev);}
  .episode details{margin-top:12px;border-top:1px dashed var(--rule);padding-top:10px;}
  .episode details summary{cursor:pointer;font-weight:700;font-size:13px;color:var(--gold-deep);}
  .episode details h4{margin:12px 0 4px;font-size:11px;text-transform:uppercase;letter-spacing:1px;color:var(--muted);}
  .episode details ul{margin:0 0 6px;padding-left:18px;font-size:13.5px;color:#4f4a40;}
  .episode details a{color:var(--gold-deep);font-weight:700;}

  @media (max-width:680px){
    .doors{grid-template-columns:1fr;}
    .episode{flex-direction:column;}
    .banner{height:200px;} .banner .banner-in{padding:22px 20px;max-width:none;}
  }
"""

# ===================== shared page assets =====================
BRAND = "Cross-Clamp Chronicles"

_ep = json.loads((HERE / "episodes.json").read_text(encoding="utf-8")) if (HERE / "episodes.json").exists() else {"podcast": {}, "episodes": []}
POD = _ep.get("podcast", {})
EPISODES = _ep.get("episodes", [])
n_entries = len(EPISODES)

APPLE_ID = (POD.get("apple_id") or "").strip()
APPLE_URL = (POD.get("apple_url") or "").strip()
if APPLE_URL:
    APPLE_EMBED_BASE = APPLE_URL.replace("https://podcasts.apple.com", "https://embed.podcasts.apple.com")
elif APPLE_ID:
    APPLE_EMBED_BASE = f"https://embed.podcasts.apple.com/us/podcast/id{APPLE_ID}"
else:
    APPLE_EMBED_BASE = ""
_SANDBOX = ('sandbox="allow-forms allow-popups allow-same-origin allow-scripts '
            'allow-storage-access-by-user-activation allow-top-navigation-by-user-activation"')
APPLE_EMBED = (
    f'<div class="player"><iframe title="Cross-Clamp Chronicles on Apple Podcasts" '
    f'allow="autoplay *; encrypted-media *; clipboard-write" frameborder="0" height="450" '
    f'style="width:100%;max-width:660px;border-radius:16px;overflow:hidden;background:transparent;" '
    f'{_SANDBOX} loading="lazy" src="{APPLE_EMBED_BASE}"></iframe></div>'
) if APPLE_EMBED_BASE else ''

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600&family=Nunito+Sans:wght@400;600;700&display=swap" rel="stylesheet">')

ANCHOR_SVG = ('<svg class="anchor" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
              'stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="4" r="2"/>'
              '<line x1="12" y1="6" x2="12" y2="22"/><line x1="7" y1="10" x2="17" y2="10"/>'
              '<path d="M4 14 a8 8 0 0 0 16 0"/></svg>')

ICON_BOOK = ('<svg viewBox="0 0 64 64" fill="#fffdf6" stroke="#a07f17" stroke-width="2.6" stroke-linejoin="round">'
             '<path d="M32 18 C26 14 16 14 11 16 V50 C16 48 26 48 32 52 Z"/>'
             '<path d="M32 18 C38 14 48 14 53 16 V50 C48 48 38 48 32 52 Z"/>'
             '<path d="M17 26 h9 M17 33 h9 M38 26 h9 M38 33 h9" stroke="#c9a227" stroke-width="2" fill="none"/></svg>')

ICON_CC = ('<svg viewBox="0 0 64 64" fill="none" stroke="#9a3b3b" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round">'
           '<rect x="8" y="12" width="48" height="34" rx="5" fill="#fffdf6"/>'
           '<path d="M13 31 h9 l4 -9 l6 17 l5 -12 l3 4 h11" stroke="#c0392b"/>'
           '<line x1="24" y1="52" x2="40" y2="52"/><line x1="32" y1="46" x2="32" y2="52"/></svg>')

ICON_TEE = ('<svg viewBox="0 0 64 64" fill="none" stroke="#2f5d8a" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M32 9 L14.3 47.1 A42 42 0 0 0 49.7 47.1 Z" fill="#fffdf6"/>'
            '<path d="M22.7 28.9 A22 22 0 0 0 41.3 28.9" stroke="#7fa6cc" stroke-width="2" stroke-dasharray="3 3"/>'
            '<path d="M18.5 38 A32 32 0 0 0 45.5 38" stroke="#7fa6cc" stroke-width="2" stroke-dasharray="3 3"/>'
            '<path d="M27 35 q5 -6 10 0 q-5 5 -10 0 z" fill="#c0392b" stroke="#9a3b3b" stroke-width="1.6"/>'
            '<circle cx="32" cy="9" r="3.2" fill="#2f5d8a"/></svg>')

def icon_ca(n):
    stripes = "".join(f'<rect x="13" y="{46 - i*7}" width="38" height="4.6" rx="1.6" fill="#d9b53e" stroke="#a07f17" stroke-width="0.8"/>' for i in range(n))
    return ('<svg viewBox="0 0 64 64" fill="none" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M9 12 h46 v38 a5 5 0 0 1 -5 5 h-36 a5 5 0 0 1 -5 -5 z" fill="#22304d" stroke="#14203a" stroke-width="2.4"/>'
            '<path d="M32 16.5 l2.2 4.5 4.9 .7 -3.6 3.4 .9 4.9 -4.4 -2.3 -4.4 2.3 .9 -4.9 -3.6 -3.4 4.9 -.7 z" fill="#d9b53e"/>'
            + stripes + '</svg>')

ICON_MIC = ('<svg viewBox="0 0 64 64" fill="none" stroke="#2f7d8a" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">'
            '<rect x="24" y="10" width="16" height="28" rx="8" fill="#fffdf6"/>'
            '<path d="M18 30 a14 14 0 0 0 28 0"/><line x1="32" y1="44" x2="32" y2="54"/>'
            '<line x1="22" y1="55" x2="42" y2="55"/></svg>')

def topnav(active):
    def lk(href, label, key):
        cls = ' class="active"' if key == active else ''
        return f'<a href="{href}"{cls}>{label}</a>'
    return ('<nav class="topnav"><a class="brand" href="index.html">' + ANCHOR_SVG + esc(BRAND) + '</a>'
            '<div class="links">' + lk("index.html", "Home", "home")
            + lk("lectures.html", "ABA Content Lecture Library", "lectures")
            + lk("critical_care.html", "Critical Care", "cc")
            + lk("tee.html", "TEE", "tee")
            + "".join(lk(f'{y["key"]}.html', y["label"], y["key"]) for y in YEARS)
            + lk("qbank.html", "Question Bank", "qbank")
            + lk("chronicles.html", "The Chronicles", "chronicles") + '</div></nav>')

FOOTER = (f'<footer>'
          f'<svg class="hills" viewBox="0 0 1200 60" preserveAspectRatio="none" aria-hidden="true">'
          f'<path d="M0,38 C200,18 420,30 640,24 C880,17 1020,38 1200,28 L1200,0 L0,0 Z" fill="#fffdf6"/></svg>'
          f'<div>{esc(BRAND)} — cardiothoracic anesthesia education from {esc(AUTHOR)}. '
          f'Questions, ideas, or corrections: <a href="mailto:{esc(CONTACT_EMAIL)}">{esc(CONTACT_EMAIL)}</a>.</div>'
          f'<div class="disclaimer">For educational purposes only; not medical advice. Views are the author&#39;s own and '
          f'do not represent any employer, institution, or professional society. &copy; {year} {esc(AUTHOR)}. Updated {today}.</div></footer>')

def shell(title, desc, inner, active, script=""):
    return (f'<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="UTF-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>{esc(title)}</title>\n<meta name="description" content="{esc(desc)}">\n'
            f'{FONTS}\n<style>{CSS}</style>\n</head>\n<body>\n<div class="wrap">\n'
            f'{topnav(active)}\n{inner}\n{FOOTER}\n</div>\n{script}\n</body>\n</html>\n')

def build_commodore_mic():
    return ('<svg class="mascot-mic" viewBox="0 0 124 146" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
            '<g transform="translate(0,4)">'
            '<rect x="56" y="56" width="13" height="34" rx="4" fill="#f0c9a8"/>'
            '<path d="M37,86 q25 -9 50 0 l5 40 q-30 10 -60 0 z" fill="#181a22"/>'
            '<path d="M53,80 L62,98 L71,80 q-9 -4 -18 0 z" fill="#f3efe6"/>'
            '<g stroke="#d9b53e" stroke-width="2.4" stroke-linecap="round">'
            '<line x1="49" y1="94" x2="75" y2="94"/><line x1="50" y1="102" x2="74" y2="102"/><line x1="51" y1="110" x2="73" y2="110"/></g>'
            '<ellipse cx="35" cy="86" rx="9" ry="5" fill="#d9b53e"/><ellipse cx="89" cy="86" rx="9" ry="5" fill="#d9b53e"/>'
            '<path d="M40,92 q-6 14 -3 28 l10 1 q1 -14 6 -27 z" fill="#181a22"/><circle cx="44" cy="120" r="5" fill="#f0c9a8"/>'
            '<path d="M43,44 q0 -16 19 -16 q19 0 19 16 l0 12 q0 13 -19 19 q-19 -6 -19 -19 z" fill="#f3d2b3"/>'
            '<path d="M43,44 q0 -17 19 -17 q19 0 19 17 q-6 -7 -19 -7 q-13 0 -19 7 z" fill="#15151a"/>'
            '<rect x="42" y="44" width="4" height="15" rx="2" fill="#15151a"/><rect x="78" y="44" width="4" height="15" rx="2" fill="#15151a"/>'
            '<path d="M49,45 l8 2" stroke="#15151a" stroke-width="2" stroke-linecap="round"/>'
            '<path d="M75,45 l-8 2" stroke="#15151a" stroke-width="2" stroke-linecap="round"/>'
            '<circle cx="54" cy="50" r="2.4" fill="#2a2018"/><circle cx="70" cy="50" r="2.4" fill="#2a2018"/>'
            '<path d="M62,52 l-2 7 l3 1" stroke="#cda584" stroke-width="1.3" fill="none" stroke-linecap="round"/>'
            '<path d="M55,63 q7 5 14 -1" stroke="#9c5f44" stroke-width="2" fill="none" stroke-linecap="round"/>'
            '<path d="M29,30 C33,7 48,5 62,12 C76,5 91,7 95,30 C80,41 70,41 62,41 C54,41 44,41 29,30 Z" fill="#15151a"/>'
            '<path d="M31,30 C36,11 48,9 62,16 C76,9 88,11 93,30" stroke="#d9b53e" stroke-width="2.4" fill="none"/>'
            '<path d="M55,17 L62,33 L69,17" stroke="#e6c558" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            # right arm + microphone, drawn last so it sits in front
            '<path d="M86,90 C91,82 91,73 85,68 l-9 5 C80,80 79,86 78,92 Z" fill="#181a22"/>'
            '<circle cx="82" cy="68" r="5.4" fill="#f0c9a8"/>'
            '<g transform="rotate(-10 82 58)">'
            '<rect x="78" y="52" width="8" height="18" rx="4" fill="#2c2f35"/>'
            '<ellipse cx="82" cy="50" rx="7.5" ry="8.5" fill="#3a3e45" stroke="#23252b" stroke-width="0.8"/>'
            '<path d="M75,47 h14 M75,50 h14 M76,53 h12" stroke="#5b616a" stroke-width="0.8" fill="none"/>'
            '<ellipse cx="79" cy="47" rx="2" ry="3" fill="#6d737c" opacity="0.6"/></g>'
            '</g></svg>')

def render_episode(ep):
    aeid = (ep.get("apple_episode_id") or "").strip()
    ap_url = f"{APPLE_URL}?i={aeid}" if (aeid and APPLE_URL) else ""
    acts = []
    if ap_url:
        acts.append(f'<a class="act-apple" href="{esc(ap_url)}" target="_blank" rel="noopener">Apple Podcasts ↗</a>')
    for _pk, _pl in (("spotify", "Spotify"), ("amazon", "Amazon Music"), ("iheart", "iHeartRadio"), ("deezer", "Deezer")):
        _pu = (ep.get("links") or {}).get(_pk)
        if _pu:
            acts.append(f'<a class="act-{_pk}" href="{esc(_pu)}" target="_blank" rel="noopener">{_pl} ↗</a>')
    if ep.get("audio"):
        acts.append(f'<a class="act-listen" href="{esc(ep["audio"])}" target="_blank" rel="noopener">▶ Listen</a>')
    if ep.get("video"):
        acts.append(f'<a class="act-watch" href="{esc(ep["video"])}" target="_blank" rel="noopener">▶ Watch</a>')
    if ep.get("article"):
        acts.append(f'<a class="act-read" href="{esc(ep["article"])}" target="_blank" rel="noopener">▤ Read</a>')
    if not acts:
        st = ep.get("status", "")
        lbl = "Coming soon" if st == "coming" else ("Planned" if st == "planned" else "")
        if lbl:
            acts.append(f'<span class="soon-tag">{lbl}</span>')
    emb = ""
    if aeid and APPLE_EMBED_BASE:
        emb = (f'<div class="player ep-player"><iframe title="{esc(ep.get("title",""))}" '
               f'allow="autoplay *; encrypted-media *; clipboard-write" frameborder="0" height="175" '
               f'style="width:100%;max-width:660px;border-radius:14px;overflow:hidden;background:transparent;" '
               f'{_SANDBOX} loading="lazy" src="{APPLE_EMBED_BASE}?i={aeid}"></iframe></div>')
    notes = ep.get("notes") or []
    refs = ep.get("references") or []
    resources = ep.get("resources") or []
    det = ""
    if notes or refs or resources:
        inner = ""
        if notes:
            inner += "<h4>Show notes</h4><ul>" + "".join(f"<li>{esc(n)}</li>" for n in notes) + "</ul>"
        if resources:
            inner += "<h4>Articles &amp; resources</h4><ul>" + "".join(
                f'<li><a href="{esc(r.get("url",""))}" target="_blank" rel="noopener">{esc(r.get("label",""))}</a></li>'
                for r in resources) + "</ul>"
        if refs:
            inner += "<h4>References</h4><ul>" + "".join(f"<li>{esc(r)}</li>" for r in refs) + "</ul>"
        det = f'<details><summary>Show notes, articles &amp; references</summary>{inner}</details>'
    _t = esc(ep.get("title", ""))
    title_html = f'<a href="{esc(ap_url)}" target="_blank" rel="noopener">{_t}</a>' if ap_url else _t
    # publish_at (ISO time with offset): keep the card hidden until that moment
    _pa = esc(ep.get("publish_at", ""))
    gate = f' data-publish-at="{_pa}" style="display:none"' if _pa else ""
    # image (optional): episode-specific cover shown on the card
    _im = esc(ep.get("image", ""))
    cover = f'<img class="ep-cover" src="{_im}" alt="{_t} cover art" loading="lazy">' if _im else ""
    return (f'<article class="episode"{gate}><div class="badge2"><span class="k">{esc(ep.get("type",""))}</span>'
            f'<span class="v">{esc(ep.get("label",""))}</span></div><div class="ebody">'
            f'<h3>{title_html}</h3><p class="when">{esc(ep.get("date",""))}</p>'
            f'<p class="sum">{esc(ep.get("summary",""))}</p>{cover}{emb}<div class="acts">{"".join(acts)}</div>{det}</div></article>')

_sb = dict(POD.get("subscribe", {}))
if APPLE_URL and not _sb.get("apple"):
    _sb["apple"] = APPLE_URL
_subs = []
for _k, _lab in (("apple", "Apple Podcasts"), ("spotify", "Spotify"), ("youtube", "YouTube"), ("amazon", "Amazon Music"), ("iheart", "iHeartRadio"), ("deezer", "Deezer"), ("pocketcasts", "Pocket Casts"), ("rss", "RSS")):
    if _sb.get(_k):
        _subs.append(f'<a href="{esc(_sb[_k])}" target="_blank" rel="noopener">{_lab}</a>')
subscribe_html = ('<div class="subscribe">' + "".join(_subs) + '</div>') if _subs else ''

def _track_card(y):
    n, live = year_counts(y)
    return (f'<a class="track" href="{y["key"]}.html"><span class="ticon">{icon_ca(int(y["label"][-1]))}</span>'
            f'<span class="ttxt"><b>{esc(y["label"])}</b><span>{esc(y.get("tagline",""))}</span>'
            f'<em>{live} available · {n} lectures</em></span></a>')
TRACKS_HTML = ('<section class="tracks-wrap"><h2 class="tracks-h">Residency Tracks</h2>'
               f'<p class="tracks-sub">{esc(RES.get("intro",""))}</p>'
               '<div class="tracks">' + "".join(_track_card(y) for y in YEARS) + '</div></section>') if YEARS else ""

# ===================== build the three pages =====================
landing_inner = f'''<header class="hero">
  <div class="hero-content">
    <h1>Cross-Clamp<br><span class="accent">Chronicles</span></h1>
    <p class="tagline">Cardiothoracic anesthesia, two ways — a lecture library mapped to the ABA content outline, and a history podcast on how the field came to be.</p>
    <p class="byline">Curated by <strong>{esc(AUTHOR)}</strong></p>
  </div>
  <div class="hero-scene">{SCENE}</div>
</header>
<div class="body">
  <p class="welcome">Welcome aboard. Choose your heading — the teaching modules, or stories from the history of cardiac surgery &amp; anesthesia.</p>
  <div class="doors">
    <a class="door lib" href="lectures.html"><div class="art">{ICON_BOOK}</div><div class="txt"><h3>ABA Content Lecture Library</h3><p>Video modules covering the ABA Advanced Cardiac Anesthesiology content outline — built for fellows and anyone brushing up.</p><div class="go">Enter the library →</div><div class="meta">{n_live} available · {n_topics} topics</div></div></a>
    <a class="door cc" href="critical_care.html"><div class="art">{ICON_CC}</div><div class="txt"><h3>Critical Care</h3><p>Shock, mechanical support, monitoring, and the post–cardiac surgery ICU — including lectures shared with the cardiac library.</p><div class="go">Enter the ICU →</div><div class="meta">{n_cc_live} available · {n_cc} lectures</div></div></a>
    <a class="door tee" href="tee.html"><div class="art">{ICON_TEE}</div><div class="txt"><h3>TEE</h3><p>Transesophageal echo from the physics up — the comprehensive exam, artifacts, ventricular function, and every valve.</p><div class="go">Enter the echo lab →</div><div class="meta">{n_tee_live} available · {n_tee} lectures</div></div></a>
    <a class="door pod" href="chronicles.html"><div class="art">{ICON_MIC}</div><div class="txt"><h3>The Chronicles</h3><p>A history podcast &amp; archive — episodes, articles, and films on the people and breakthroughs behind modern cardiac care.</p><div class="go">Open the Chronicles →</div><div class="meta">{n_entries} entries &amp; growing</div></div></a>
  </div>
  {TRACKS_HTML}
  {gallery_html(limit=4, heading="Latest Lectures", sub="Fresh video modules — tap to watch on YouTube.", more_link="lectures.html")}
</div>'''

lectures_inner = f'''<header class="banner">{SCENE}
  <div class="banner-in"><h1>ABA Content<br>Lecture Library</h1><p class="sub">Video modules, mapped to the ABA content outline.</p></div>
</header>
<div class="stats">
  <div class="stat"><span class="n">{n_sections}</span><span class="l">ABA Sections</span></div>
  <div class="stat"><span class="n">{n_topics}</span><span class="l">Outline Topics</span></div>
  <div class="stat"><span class="n" id="stat-live">{n_live}</span><span class="l">Now Streaming</span></div>
</div>
<div class="body">
  <p class="welcome">Available lectures are linked; the library grows as new talks are recorded. Search or filter to find a topic.</p>
  {gallery_html()}
  <div class="toolbar">
    <input type="search" id="search" placeholder="Search topics and lectures…" aria-label="Search">
    <label><input type="checkbox" id="liveOnly"> Show available lectures only</label>
  </div>
  <nav class="secnav" aria-label="Jump to section">{nav}</nav>
  {"".join(sections_html)}
</div>'''

cc_sections = []
for i, g in enumerate(CC["groups"]):
    lis = "".join(lecture_link(s, cross_tag=False) for s in g["lectures"])
    cc_sections.append(
        f'<section class="aba tint-{i%6}" id="cc-{i+1}">'
        f'<h2><span class="letter">{i+1}</span>{esc(g["title"])}</h2>'
        f'<p class="section-meta">{esc(g.get("meta",""))}</p>'
        f'<div class="items"><div class="item"><ul class="lectures">{lis}</ul></div></div></section>')
cc_inner = f'''<header class="banner">{SCENE}
  <div class="banner-in"><h1>Critical Care<br>Library</h1><p class="sub">The cardiovascular ICU — shock, support, and recovery.</p></div>
</header>
<div class="stats">
  <div class="stat"><span class="n">{len(CC["groups"])}</span><span class="l">Topic Areas</span></div>
  <div class="stat"><span class="n">{n_cc}</span><span class="l">Lectures</span></div>
  <div class="stat"><span class="n">{n_cc_live}</span><span class="l">Now Streaming</span></div>
</div>
<div class="body">
  <div class="cc-intro">{ICON_CC}<p>{esc(CC.get("intro",""))}</p></div>
  {gallery_html(only=CC_SLUGS, sub="Critical care lectures available now — tap a card to play on YouTube.")}
  <div class="toolbar">
    <label><input type="checkbox" id="liveOnly"> Show available lectures only</label>
  </div>
  {"".join(cc_sections)}
</div>'''

tee_sections = []
for i, g in enumerate(TEE["groups"]):
    lis = "".join(lecture_link(s, cross_tag=False) for s in g["lectures"])
    tee_sections.append(
        f'<section class="aba tint-{i%6}" id="tee-{i+1}">'
        f'<h2><span class="letter">{i+1}</span>{esc(g["title"])}</h2>'
        f'<p class="section-meta">{esc(g.get("meta",""))}</p>'
        f'<div class="items"><div class="item"><ul class="lectures">{lis}</ul></div></div></section>')
tee_inner = f'''<header class="banner">{SCENE}
  <div class="banner-in"><h1>TEE<br>Library</h1><p class="sub">Transesophageal echo — from the physics to the valves.</p></div>
</header>
<div class="stats">
  <div class="stat"><span class="n">{len(TEE["groups"])}</span><span class="l">Topic Areas</span></div>
  <div class="stat"><span class="n">{n_tee}</span><span class="l">Lectures</span></div>
  <div class="stat"><span class="n">{n_tee_live}</span><span class="l">Now Streaming</span></div>
</div>
<div class="body">
  <div class="cc-intro tee-intro">{ICON_TEE}<p>{esc(TEE.get("intro",""))}</p></div>
  {gallery_html(only=TEE_SLUGS, sub="TEE lectures available now — tap a card to play on YouTube.")}
  <div class="toolbar">
    <label><input type="checkbox" id="liveOnly"> Show available lectures only</label>
  </div>
  {"".join(tee_sections)}
</div>'''

def year_inner(y):
    secs = []
    for i, g in enumerate(y["groups"]):
        lis = "".join(lecture_link(s, cross_tag=False) for s in g["lectures"])
        secs.append(
            f'<section class="aba tint-{i%6}" id="{y["key"]}-{i+1}">'
            f'<h2><span class="letter">{i+1}</span>{esc(g["title"])}</h2>'
            f'<p class="section-meta">{esc(g.get("meta",""))}</p>'
            f'<div class="items"><div class="item"><ul class="lectures">{lis}</ul></div></div></section>')
    n, live = year_counts(y)
    return f'''<header class="banner">{SCENE}
  <div class="banner-in"><h1>{esc(y["label"])}<br>Track</h1><p class="sub">{esc(y.get("tagline",""))}</p></div>
</header>
<div class="stats">
  <div class="stat"><span class="n">{len(y["groups"])}</span><span class="l">Topic Areas</span></div>
  <div class="stat"><span class="n">{n}</span><span class="l">Lectures</span></div>
  <div class="stat"><span class="n">{live}</span><span class="l">Now Streaming</span></div>
</div>
<div class="body">
  <div class="cc-intro ca-intro">{icon_ca(int(y["label"][-1]))}<p>{esc(y.get("intro",""))}</p></div>
  {gallery_html(only=year_slugs(y), sub=y["label"] + " lectures available now — tap a card to play on YouTube.")}
  <div class="toolbar">
    <label><input type="checkbox" id="liveOnly"> Show available lectures only</label>
  </div>
  {"".join(secs)}
  <p class="welcome">Looking for something else? Every lecture lives in the <a href="lectures.html">full ABA library</a>.</p>
</div>'''

SCRIPT_LECTURES = """<script>
(function(){
  var items = Array.from(document.querySelectorAll('.item'));
  var sections = Array.from(document.querySelectorAll('section.aba'));
  var search = document.getElementById('search');
  if(search){ search.addEventListener('input', function(){
    var q = search.value.toLowerCase().trim();
    items.forEach(function(it){ it.style.display = (!q || it.textContent.toLowerCase().includes(q)) ? '' : 'none'; });
    sections.forEach(function(s){
      var any = Array.from(s.querySelectorAll('.item')).some(function(i){ return i.style.display!=='none'; });
      s.style.display = any ? '' : 'none';
    });
  }); }
  var lo = document.getElementById('liveOnly');
  if(lo){ lo.addEventListener('change', function(e){ document.body.classList.toggle('live-only', e.target.checked); }); }
})();
</script>"""

SCRIPT_PUBLISH_AT = """<script>
(function(){
  function show(){
    document.querySelectorAll('.episode[data-publish-at]').forEach(function(el){
      var wait = Date.parse(el.getAttribute('data-publish-at')) - Date.now();
      if(!(wait > 0)){ el.style.display = ''; el.removeAttribute('data-publish-at'); }
      else if(wait < 86400000){ setTimeout(show, wait + 500); }
    });
  }
  show();
})();
</script>"""

chron_inner = f'''<header class="banner">{SCENE}
  <div class="banner-in"><h1>Cross-Clamp<br>Chronicles</h1><p class="sub">A history podcast &amp; archive.</p></div>
</header>
<div class="body">
  <div class="mascot-wrap">{build_commodore_mic()}<div class="mtext">“{esc(POD.get("blurb",""))}”</div></div>
  {subscribe_html}
  {APPLE_EMBED}
  {"".join(render_episode(e) for e in EPISODES)}
</div>
{SCRIPT_PUBLISH_AT}'''

(HERE / "index.html").write_text(
    shell(BRAND, f"Cardiothoracic anesthesia lectures and a history podcast, from {AUTHOR}.", landing_inner, "home"),
    encoding="utf-8")
(HERE / "lectures.html").write_text(
    shell("ABA Content Lecture Library · " + BRAND, "Video lectures mapped to the ABA Advanced Cardiac Anesthesiology content outline.", lectures_inner, "lectures", SCRIPT_LECTURES),
    encoding="utf-8")
(HERE / "critical_care.html").write_text(
    shell("Critical Care · " + BRAND, "Critical care lectures for the cardiovascular ICU: shock, mechanical circulatory support, monitoring, and post-cardiac surgery care.", cc_inner, "cc", SCRIPT_LECTURES),
    encoding="utf-8")
(HERE / "tee.html").write_text(
    shell("TEE · " + BRAND, "Transesophageal echocardiography lectures: ultrasound physics, the comprehensive exam, artifacts, ventricular function, and the valves.", tee_inner, "tee", SCRIPT_LECTURES),
    encoding="utf-8")
for y in YEARS:
    (HERE / f'{y["key"]}.html').write_text(
        shell(f'{y["label"]} Track · ' + BRAND, f'{y["label"]} resident lecture track: ' + y.get("tagline", ""),
              year_inner(y), y["key"], SCRIPT_LECTURES),
        encoding="utf-8")
(HERE / "chronicles.html").write_text(
    shell("The Chronicles · " + BRAND, POD.get("blurb", "A history podcast on cardiac surgery and anesthesia."), chron_inner, "chronicles"),
    encoding="utf-8")

print("Wrote index.html, lectures.html, critical_care.html, tee.html, chronicles.html")
print(f"tee: groups={len(TEE['groups'])} lectures={n_tee} streaming={n_tee_live}")
for _y in YEARS:
    print(f"{_y['label']}: wrote {_y['key']}.html lectures={year_counts(_y)[0]} streaming={year_counts(_y)[1]}")
print(f"critical care: groups={len(CC['groups'])} lectures={n_cc} streaming={n_cc_live}")
print(f"lectures: sections={n_sections} topics={n_topics} recorded={n_recorded} streaming={n_live}; episodes={n_entries}")
