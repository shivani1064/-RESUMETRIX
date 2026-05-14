import streamlit as st


GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
  --bg:        #14101F;   /* deep midnight purple */
  --surface:   #1F1830;   /* card */
  --surface-2: #2C2342;   /* raised */
  --border:    #3D3158;   /* subtle */
  --text:      #ECE6F2;   /* soft lavender (NOT white) */
  --text-dim:  #9A8FB3;
  --gold:      #FFB659;   /* primary warm gold */
  --rose:      #E84D8A;   /* secondary vivid rose */
  --green:     #6BD8A4;   /* mint */
  --amber:     #FFD166;   /* yellow */
  --red:       #FF6573;   /* warm red */
}

/* ── Base ─────────────────────────────────────────────────────────────── */
.stApp { background: var(--bg); color: var(--text); font-family: 'Space Grotesk', sans-serif; }
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1200px; }

section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0E1428 0%, #0A0E1A 100%);
  border-right: 1px solid var(--border);
}
section[data-testid="stSidebar"] * { color: var(--text); }
section[data-testid="stSidebar"] .block-container { padding-top: 1.5rem; }

/* ── Headings ─────────────────────────────────────────────────────────── */
h1, h2, h3, h4, h5 {
  color: var(--text);
  font-family: 'JetBrains Mono', monospace;
  letter-spacing: -0.01em;
}
h1, h2 { font-weight: 700; }

/* ── Hero ─────────────────────────────────────────────────────────────── */
.app-hero {
  position: relative;
  padding: 22px 24px;
  margin-bottom: 22px;
  background:
    radial-gradient(circle at 0% 0%, rgba(255,182,89,0.14) 0%, transparent 40%),
    radial-gradient(circle at 100% 100%, rgba(232,77,138,0.14) 0%, transparent 40%),
    var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  overflow: hidden;
}
.app-hero::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0;
  height: 2px;
  background: linear-gradient(90deg, transparent, var(--gold), var(--rose), transparent);
  animation: scan 3s linear infinite;
}
@keyframes scan {
  0%   { transform: translateX(-100%); }
  100% { transform: translateX(100%); }
}
.app-hero .row { display: flex; align-items: center; gap: 16px; }
.app-hero .glyph {
  font-size: 1.8rem;
  filter: drop-shadow(0 0 8px var(--gold));
}
.app-hero .title {
  font-family: 'JetBrains Mono', monospace;
  font-size: 1.55rem;
  font-weight: 700;
  background: linear-gradient(90deg, var(--gold), var(--rose));
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
.app-hero .subtitle {
  color: var(--text-dim);
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.78rem;
  letter-spacing: 0.05em;
  margin-top: 2px;
}
.app-hero .badge {
  display: inline-block;
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.62rem;
  padding: 2px 8px;
  border: 1px solid var(--gold);
  color: var(--gold);
  border-radius: 3px;
  margin-top: 8px;
  letter-spacing: 0.18em;
  text-transform: uppercase;
}

/* ── Cards ────────────────────────────────────────────────────────────── */
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 18px 20px;
  margin-bottom: 14px;
  transition: border-color 0.2s, box-shadow 0.2s;
}
.card:hover {
  border-color: var(--gold);
  box-shadow: 0 0 24px rgba(255,182,89,0.12);
}

/* ── Stepper ──────────────────────────────────────────────────────────── */
.stepper { display: flex; align-items: center; gap: 8px; margin: 12px 0 22px; }
.step-dot {
  display: flex; align-items: center; gap: 6px;
  padding: 8px 16px;
  border-radius: 4px;
  background: var(--surface);
  border: 1px solid var(--border);
  color: var(--text-dim);
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.78rem;
  font-weight: 500;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  text-decoration: none;
  cursor: pointer;
  transition: border-color 0.15s, color 0.15s, box-shadow 0.15s;
}
.step-dot:hover {
  border-color: var(--gold);
  color: var(--gold);
  text-decoration: none;
}
.step-dot.active {
  background: linear-gradient(135deg, rgba(255,182,89,0.18), rgba(232,77,138,0.10));
  border-color: var(--gold);
  color: var(--gold);
  box-shadow: 0 0 18px rgba(255,182,89,0.30);
}
.step-dot.done {
  background: rgba(232,77,138,0.08);
  color: var(--rose);
  border-color: rgba(232,77,138,0.5);
}
.step-bar { flex: 1; height: 1px; background: var(--border); }
.step-bar.done { background: linear-gradient(90deg, var(--rose), var(--gold)); height: 2px; }

/* ── Verdict banner ───────────────────────────────────────────────────── */
.verdict {
  padding: 14px 18px;
  border-radius: 8px;
  font-family: 'JetBrains Mono', monospace;
  font-weight: 500;
  display: flex; align-items: center; gap: 12px;
  margin: 10px 0 18px;
  border: 1px solid;
  letter-spacing: 0.02em;
}
.verdict.green { background: rgba(107,216,164,0.10); border-color: var(--green); color: var(--green); box-shadow: 0 0 18px rgba(107,216,164,0.14); }
.verdict.amber { background: rgba(255,209,102,0.10); border-color: var(--amber); color: var(--amber); box-shadow: 0 0 18px rgba(255,209,102,0.14); }
.verdict.red   { background: rgba(255,101,115,0.10); border-color: var(--red);   color: var(--red);   box-shadow: 0 0 18px rgba(255,101,115,0.14); }

/* ── Skill chips ──────────────────────────────────────────────────────── */
.chip {
  display: inline-block;
  padding: 4px 10px;
  margin: 3px 4px 3px 0;
  border-radius: 4px;
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.72rem;
  background: var(--surface);
  color: var(--text-dim);
  border: 1px solid var(--border);
  letter-spacing: 0.02em;
}
.chip.match   { color: var(--green); border-color: rgba(107,216,164,0.5); background: rgba(107,216,164,0.10); }
.chip.missing { color: var(--red);   border-color: rgba(255,101,115,0.5); background: rgba(255,101,115,0.10); }

/* ── History ──────────────────────────────────────────────────────────── */
.history-item {
  display: flex; justify-content: space-between;
  padding: 8px 10px;
  border-radius: 4px;
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.76rem;
  color: var(--text-dim);
  border-left: 2px solid var(--border);
  margin-bottom: 4px;
  transition: all 0.15s;
}
.history-item:hover { border-left-color: var(--gold); color: var(--text); background: rgba(255,182,89,0.06); }

/* ── Footer nav ───────────────────────────────────────────────────────── */
.footer-nav { display: flex; justify-content: space-between; margin-top: 22px; }

/* ── Streamlit overrides ──────────────────────────────────────────────── */
button[kind="primary"], div[data-testid="stBaseButton-primary"] button {
  background: linear-gradient(135deg, var(--gold), var(--rose)) !important;
  color: #14101F !important;
  border: none !important;
  font-family: 'JetBrains Mono', monospace !important;
  font-weight: 700 !important;
  letter-spacing: 0.08em !important;
  text-transform: uppercase !important;
  border-radius: 6px !important;
  transition: transform 0.1s, box-shadow 0.2s !important;
}
button[kind="primary"]:hover, div[data-testid="stBaseButton-primary"] button:hover {
  transform: translateY(-1px);
  box-shadow: 0 0 24px rgba(255,182,89,0.50) !important;
}

button[kind="secondary"], div[data-testid="stBaseButton-secondary"] button {
  background: var(--surface) !important;
  color: var(--text) !important;
  border: 1px solid var(--border) !important;
  font-family: 'JetBrains Mono', monospace !important;
  border-radius: 6px !important;
  letter-spacing: 0.05em !important;
}
button[kind="secondary"]:hover, div[data-testid="stBaseButton-secondary"] button:hover {
  border-color: var(--gold) !important;
  color: var(--gold) !important;
}

/* Inputs */
.stTextArea textarea, .stTextInput input, .stSelectbox div[data-baseweb="select"] {
  background: var(--surface) !important;
  color: var(--text) !important;
  border: 1px solid var(--border) !important;
  font-family: 'JetBrains Mono', monospace !important;
  font-size: 0.85rem !important;
  border-radius: 6px !important;
}
.stTextArea textarea:focus, .stTextInput input:focus {
  border-color: var(--gold) !important;
  box-shadow: 0 0 0 1px var(--gold) !important;
  outline: none !important;
}

/* File uploader */
section[data-testid="stFileUploaderDropzone"] {
  background: var(--surface) !important;
  border: 1px dashed var(--border) !important;
  border-radius: 8px !important;
}
section[data-testid="stFileUploaderDropzone"]:hover { border-color: var(--gold) !important; }
section[data-testid="stFileUploaderDropzone"] * { color: var(--text-dim) !important; }
section[data-testid="stFileUploaderDropzone"] button {
  background: var(--surface-2) !important;
  border: 1px solid var(--border) !important;
  color: var(--text) !important;
}

/* Expanders */
details[data-testid="stExpander"] {
  background: var(--surface) !important;
  border: 1px solid var(--border) !important;
  border-radius: 8px !important;
  margin-bottom: 10px !important;
}
details[data-testid="stExpander"] summary {
  font-family: 'JetBrains Mono', monospace !important;
  color: var(--text) !important;
  letter-spacing: 0.02em !important;
}
details[data-testid="stExpander"][open] { border-color: var(--gold) !important; }

/* Captions */
[data-testid="stCaptionContainer"], .stCaption {
  color: var(--text-dim) !important;
  font-family: 'JetBrains Mono', monospace !important;
  font-size: 0.74rem !important;
}

/* Progress bar */
.stProgress > div > div > div { background: linear-gradient(90deg, var(--gold), var(--rose)) !important; }

/* Alerts */
[data-testid="stAlert"] {
  font-family: 'JetBrains Mono', monospace !important;
  border-radius: 6px !important;
  border-left: 3px solid var(--gold) !important;
}

/* Radio + tabs */
.stRadio > div {
  background: var(--surface);
  padding: 10px;
  border-radius: 8px;
  border: 1px solid var(--border);
}
.stRadio label { color: var(--text) !important; font-family: 'JetBrains Mono', monospace !important; }

/* Markdown */
.stMarkdown { color: var(--text); }
.stMarkdown p, .stMarkdown li { color: var(--text); }
.stMarkdown a { color: var(--gold); text-decoration: none; border-bottom: 1px dotted var(--gold); }
.stMarkdown a:hover { color: var(--rose); border-color: var(--rose); }
.stMarkdown code {
  background: var(--surface-2) !important;
  color: var(--gold) !important;
  padding: 1px 6px !important;
  border-radius: 3px !important;
  font-family: 'JetBrains Mono', monospace !important;
}

/* Subheaders */
.stSubheader { font-family: 'JetBrains Mono', monospace !important; }

/* Spinner */
.stSpinner > div { border-top-color: var(--gold) !important; }

/* HR */
hr { border-color: var(--border) !important; }

/* ── Kill all remaining whites ────────────────────────────────────────── */
/* BaseWeb popovers (selectbox menu, autocomplete, tooltips) */
div[data-baseweb="popover"], div[data-baseweb="menu"], div[data-baseweb="tooltip"],
ul[role="listbox"], li[role="option"] {
  background: var(--surface-2) !important;
  color: var(--text) !important;
  border: 1px solid var(--border) !important;
}
li[role="option"]:hover, li[aria-selected="true"] {
  background: rgba(255,182,89,0.12) !important;
  color: var(--gold) !important;
}

/* Selectbox / multiselect closed state */
div[data-baseweb="select"] > div {
  background: var(--surface) !important;
  color: var(--text) !important;
  border-color: var(--border) !important;
}

/* Dataframe / table */
[data-testid="stTable"], [data-testid="stDataFrame"] {
  background: var(--surface) !important;
  color: var(--text) !important;
}
[data-testid="stTable"] *, [data-testid="stDataFrame"] * {
  color: var(--text) !important;
  background-color: transparent !important;
}

/* Download button */
[data-testid="stDownloadButton"] button {
  background: var(--surface-2) !important;
  color: var(--text) !important;
  border: 1px solid var(--gold) !important;
  font-family: 'JetBrains Mono', monospace !important;
  font-weight: 600 !important;
  letter-spacing: 0.05em !important;
  border-radius: 6px !important;
}
[data-testid="stDownloadButton"] button:hover {
  background: rgba(255,182,89,0.12) !important;
  color: var(--gold) !important;
  box-shadow: 0 0 16px rgba(255,182,89,0.30) !important;
}

/* Number input, date input, time input */
div[data-baseweb="input"], div[data-baseweb="base-input"] {
  background: var(--surface) !important;
  color: var(--text) !important;
}
div[data-baseweb="input"] input, div[data-baseweb="base-input"] input {
  background: var(--surface) !important;
  color: var(--text) !important;
}

/* Toolbar / menu icons */
button[kind="header"], [data-testid="stMainMenu"] button, [data-testid="stToolbar"] button {
  background: transparent !important;
  color: var(--text-dim) !important;
}
button[kind="header"]:hover { color: var(--gold) !important; }

/* Scrollbar */
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--surface-2); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: var(--gold); }

/* Status widgets */
[data-testid="stStatusWidget"] { background: var(--surface) !important; color: var(--text) !important; }

/* Make sure no element falls back to white */
.stApp, .stApp * {
  -webkit-font-smoothing: antialiased;
}
</style>
"""


def inject_css():
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def hero():
    st.markdown(
        """
        <div class="app-hero">
          <div class="row">
            <div class="glyph">▰▱</div>
            <div>
              <div class="title">RESUMETRIX</div>
              <div class="subtitle">match · score · optimize · ship</div>
              <div class="badge">v2.0 · jd-perfect engine</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def stepper(current: int):
    labels = ["Analyze", "Generate"]
    parts = []
    for i, label in enumerate(labels, start=1):
        cls = "active" if i == current else ("done" if i < current else "")
        marker = f"0{i}"
        parts.append(
            f'<a href="?step={i}" target="_self" class="step-dot {cls}">'
            f'{marker} · {label}</a>'
        )
        if i < len(labels):
            bar_cls = "done" if i < current else ""
            parts.append(f'<div class="step-bar {bar_cls}"></div>')
    st.markdown(f'<div class="stepper">{"".join(parts)}</div>', unsafe_allow_html=True)


def _ring_color(pct: float) -> str:
    if pct >= 65:
        return "#FFB659"   # gold = strong
    if pct >= 40:
        return "#FFD166"   # amber = warn
    return "#E84D8A"       # rose = weak


def score_ring(value: float, maximum: float, label: str, suffix: str = ""):
    pct = max(0.0, min(1.0, value / maximum if maximum else 0))
    color = _ring_color(pct * 100)
    radius = 52
    circ = 2 * 3.14159 * radius
    dash = circ * pct
    display_val = f"{int(round(value))}{suffix}"

    svg = f"""
    <div style="text-align:center">
      <svg width="140" height="140" viewBox="0 0 140 140">
        <defs>
          <filter id="glow-{label.replace(' ', '')}">
            <feGaussianBlur stdDeviation="2.5" result="b"/>
            <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
          </filter>
        </defs>
        <circle cx="70" cy="70" r="{radius}" fill="none" stroke="#2C2342" stroke-width="10"/>
        <circle cx="70" cy="70" r="{radius}" fill="none" stroke="{color}" stroke-width="10"
          stroke-dasharray="{dash:.2f} {circ:.2f}" stroke-linecap="round"
          transform="rotate(-90 70 70)" filter="url(#glow-{label.replace(' ', '')})"/>
        <text x="70" y="74" text-anchor="middle" font-size="26" font-weight="700" fill="#ECE6F2"
          font-family="'JetBrains Mono', monospace">{display_val}</text>
        <text x="70" y="94" text-anchor="middle" font-size="10" fill="#9A8FB3"
          font-family="'JetBrains Mono', monospace" letter-spacing="0.1em">/ {int(maximum)}{suffix}</text>
      </svg>
      <div style="font-family:'JetBrains Mono',monospace;font-weight:600;color:#ECE6F2;
                  margin-top:4px;font-size:0.78rem;letter-spacing:0.08em;text-transform:uppercase">
        {label}
      </div>
    </div>
    """
    st.markdown(svg, unsafe_allow_html=True)


def verdict_banner(match_score: int, ats_score: int):
    combined = (match_score + ats_score) / 2
    if combined >= 70:
        cls, icon, msg = "green", "▰▰▰", "STRONG FIT  ·  resume is ready to ship"
    elif combined >= 45:
        cls, icon, msg = "amber", "▰▰▱", "PARTIAL FIT  ·  close a few keyword gaps before applying"
    else:
        cls, icon, msg = "red", "▰▱▱", "WEAK FIT  ·  significant gaps  ·  consider a targeted rewrite"
    st.markdown(
        f'<div class="verdict {cls}"><span style="font-size:0.95rem;letter-spacing:0.1em">{icon}</span>{msg}</div>',
        unsafe_allow_html=True,
    )


def skill_chips(skills, variant: str = "match", limit: int = 20):
    if not skills:
        st.caption("none")
        return
    items = sorted(list(skills))[:limit]
    html = "".join(f'<span class="chip {variant}">{s}</span>' for s in items)
    st.markdown(html, unsafe_allow_html=True)
