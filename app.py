import json
import time
from datetime import datetime
from io import BytesIO
import unicodedata

import streamlit as st

from pipeline import run_pipeline

# PDF generation
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm

# ----------------------------
# Page config
# ----------------------------
st.set_page_config(
    page_title="REYsearch",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ----------------------------
# Minimal EY styling (Yellow / Black / White)
# Make UI ELEMENTS bigger (NOT fonts)
# Do NOT modify theme colors
# ----------------------------
EY_YELLOW = "#FFE600"
EY_BLACK = "#0B0B0C"
EY_WHITE = "#FFFFFF"

CSS = f"""
<style>
    :root {{
        --ey-yellow: {EY_YELLOW};
        --ey-black: {EY_BLACK};
        --ey-white: {EY_WHITE};

        --surface: rgba(255,255,255,0.035);
        --border: rgba(255, 230, 0, 0.18);
        --border-strong: rgba(255, 230, 0, 0.28);
        --muted: rgba(255,255,255,0.70);
        --muted-2: rgba(255,255,255,0.55);
        --shadow: 0 10px 30px rgba(0,0,0,0.45);
    }}

    /* App background */
    .stApp {{
        background: var(--ey-black);
        color: var(--ey-white);
    }}

    /* Centered premium layout */
    .block-container {{
        padding-top: 1.25rem;
        padding-bottom: 2.25rem;
        max-width: 1160px;
    }}

    /* Hide Streamlit default menu/footer for cleaner product feel */
    #MainMenu {{ visibility: hidden; }}
    footer {{ visibility: hidden; }}
    header {{ visibility: hidden; }}

    /* Subtle top glow band */
    .ey-topglow {{
        position: relative;
        border-radius: 20px;
        padding: 16px 16px 12px 16px;
        background: linear-gradient(
            180deg,
            rgba(255,230,0,0.09) 0%,
            rgba(255,255,255,0.0) 55%
        );
        border: 1px solid rgba(255,230,0,0.10);
        box-shadow: var(--shadow);
        margin-bottom: 14px;
    }}

    /* Brand lockup */
    .ey-brand {{
        display: flex;
        align-items: baseline;
        gap: 10px;
        justify-content: space-between;
        flex-wrap: wrap;
    }}

    .ey-title {{
        font-weight: 800;
        letter-spacing: 0.4px;
        margin: 0;
        line-height: 1.05;
        font-size: 2.15rem;
    }}

    .ey-title .ey-yellow {{
        color: var(--ey-yellow);
    }}

    .ey-subtitle {{
        color: var(--muted);
        margin-top: 6px;
        font-size: 1rem;
    }}

    /* Minimal header divider */
    .ey-line {{
        height: 3px;
        width: 100%;
        background: linear-gradient(90deg, var(--ey-yellow) 0%, rgba(255,230,0,0.12) 60%, rgba(255,230,0,0.0) 100%);
        border-radius: 999px;
        margin: 0.9rem 0 0.1rem 0;
    }}

    /* Cards - more modern */
    .ey-card {{
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 18px 18px;
        box-shadow: 0 10px 25px rgba(0,0,0,0.25);
        backdrop-filter: blur(6px);
    }}

    /* INPUT - bigger element only */
    .stTextInput input {{
        background: rgba(255,255,255,0.045) !important;
        color: var(--ey-white) !important;
        border: 1px solid var(--border) !important;
        border-radius: 14px !important;

        padding: 1.05rem 1rem !important;     /* bigger element */
        line-height: 1.2 !important;
        box-shadow: none !important;
        outline: none !important;
    }}

    .stTextInput input:focus {{
        border: 1px solid var(--border-strong) !important;
        box-shadow: 0 0 0 3px rgba(255,230,0,0.12) !important;
    }}

    /* BUTTON - bigger, modern */
    .stButton > button {{
        background: var(--ey-yellow);
        color: #000;
        border: 1px solid rgba(255,230,0,0.70);
        border-radius: 14px;
        font-weight: 800;

        padding: 0.95rem 1.15rem;            /* bigger element */
        min-height: 54px;                    /* bigger element */
        transition: transform 140ms ease, box-shadow 140ms ease, filter 140ms ease;
        box-shadow: 0 10px 22px rgba(0,0,0,0.35);
    }}

    .stButton > button:hover {{
        transform: translateY(-1px);
        filter: brightness(0.98);
        box-shadow: 0 14px 28px rgba(0,0,0,0.45);
    }}

    .stButton > button:active {{
        transform: translateY(0px);
        box-shadow: 0 8px 16px rgba(0,0,0,0.35);
    }}

    /* Tabs - more modern with underline indicator */
    button[role="tab"] {{
        background: rgba(255,255,255,0.025) !important;
        border: 1px solid rgba(255,230,0,0.12) !important;
        color: var(--ey-white) !important;
        border-radius: 14px !important;

        padding: 12px 18px !important;        /* bigger element */
        margin-right: 10px !important;
        min-height: 48px !important;          /* bigger element */
        position: relative;
        overflow: hidden;
    }}

    button[role="tab"][aria-selected="true"] {{
        background: rgba(255,230,0,0.10) !important;
        border: 1px solid rgba(255,230,0,0.30) !important;
    }}

    button[role="tab"][aria-selected="true"]::after {{
        content: "";
        position: absolute;
        left: 14px;
        right: 14px;
        bottom: 6px;
        height: 3px;
        border-radius: 999px;
        background: var(--ey-yellow);
        opacity: 0.9;
    }}

    /* Progress bar - thicker and rounded */
    div[data-testid="stProgressBar"] > div {{
        height: 12px;
        border-radius: 999px;
    }}

    /* Download buttons - match primary style */
    div[data-testid="stDownloadButton"] > button {{
        padding: 0.95rem 1.15rem !important;
        min-height: 54px !important;
        border-radius: 14px !important;
        font-weight: 800 !important;
        border: 1px solid rgba(255,230,0,0.70) !important;
        background: var(--ey-yellow) !important;
        color: #000 !important;
        box-shadow: 0 10px 22px rgba(0,0,0,0.35) !important;
    }}

    /* Subtle footer */
    .ey-footer {{
        color: var(--muted-2);
        font-size: 0.85rem;
        margin-top: 1.9rem;
    }}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ----------------------------
# Helpers
# ----------------------------
def safe_str(x):
    if x is None:
        return ""
    if isinstance(x, str):
        return x
    try:
        return json.dumps(x, indent=2, default=str)
    except Exception:
        return str(x)


def make_txt_export(topic, report, feedback):
    dt = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return (
        f"REYsearch — Intelligence &amp; Insights\n"
        f"Topic: {topic}\n"
        f"Generated: {dt}\n"
        f"{'-'*60}\n\n"
        f"RESEARCH REPORT\n\n{safe_str(report)}\n\n"
        f"{'-'*60}\n\n"
        f"CRITIC FEEDBACK\n\n{safe_str(feedback)}\n"
    )


def _wrap_text_to_lines(text, max_chars=100):
    """Simple wrapping by character count (fast + reliable for PDF)."""
    text = (text or "").replace("\r", "")
    lines = []
    for paragraph in text.split("\n"):
        if not paragraph.strip():
            lines.append("")
            continue
        while len(paragraph) > max_chars:
            cut = paragraph.rfind(" ", 0, max_chars)
            if cut == -1:
                cut = max_chars
            lines.append(paragraph[:cut].rstrip())
            paragraph = paragraph[cut:].lstrip()
        lines.append(paragraph)
    return lines


def normalize_pdf_text(text: str) -> str:
    """Normalize text for ReportLab default fonts (avoid unicode glyph issues)."""
    if text is None:
        return ""
    if not isinstance(text, str):
        text = safe_str(text)

    # Normalize unicode (compat form) to reduce odd glyphs
    text = unicodedata.normalize("NFKC", text)

    # Replace common unicode dash/hyphen variants with ASCII hyphen
    dash_variants = {
        "\u2010": "-",  # Hyphen
        "\u2011": "-",  # Non-breaking hyphen
        "\u2012": "-",  # Figure dash
        "\u2013": "-",  # En dash
        "\u2014": "-",  # Em dash
        "\u2015": "-",  # Horizontal bar
        "\u2212": "-",  # Minus sign
        "\u00AD": "",   # Soft hyphen (usually invisible; can render weird)
    }
    for k, v in dash_variants.items():
        text = text.replace(k, v)

    # Optional: replace curly quotes that sometimes cause issues (safe to keep if you want)
    text = text.replace("\u2018", "'").replace("\u2019", "'")
    text = text.replace("\u201C", '"').replace("\u201D", '"')

    return text

def make_pdf_bytes(topic, report, feedback):
    """Generate a clean PDF (A4) using ReportLab, returned as bytes."""
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Layout constants
    left = 2.0 * cm
    top = height - 2.0 * cm
    bottom = 2.0 * cm
    y = top

    # PDF colors
    EY_YELLOW_RGB = (1, 0.9, 0)     # EY-like yellow
    BLACK_RGB = (0, 0, 0)           # pure black
    DARK_GRAY_RGB = (0.15, 0.15, 0.15)

    c.setTitle("REYsearch Report")

    # Header band (yellow)
    c.setFillColorRGB(*EY_YELLOW_RGB)
    c.rect(0, height - 1.2 * cm, width, 1.2 * cm, fill=1, stroke=0)

    # Header title text (use ASCII hyphen instead of em dash)
    c.setFillColorRGB(*BLACK_RGB)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(left, height - 0.85 * cm, "REYsearch - Intelligence & Insights")

    # Section title
    y -= 2.0 * cm
    c.setFillColorRGB(*BLACK_RGB)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(left, y, "Research Report")

    # Meta
    y -= 0.7 * cm
    c.setFont("Helvetica", 10)
    c.setFillColorRGB(*DARK_GRAY_RGB)
    dt = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.drawString(left, y, f"Topic: {normalize_pdf_text(topic)}")
    y -= 0.5 * cm
    c.drawString(left, y, f"Generated: {dt}")

    def draw_section(title, body_text):
        nonlocal y
        y -= 1.0 * cm
        if y < bottom + 2 * cm:
            c.showPage()
            y = top

        # Section heading
        c.setFillColorRGB(*BLACK_RGB)
        c.setFont("Helvetica-Bold", 13)
        c.drawString(left, y, normalize_pdf_text(title))

        # Body
        y -= 0.65 * cm
        c.setFont("Helvetica", 10)
        c.setFillColorRGB(*BLACK_RGB)

        # Normalize BEFORE wrapping to avoid odd dash glyphs
        body_clean = normalize_pdf_text(safe_str(body_text))
        lines = _wrap_text_to_lines(body_clean, max_chars=110)

        for line in lines:
            if y < bottom:
                c.showPage()
                y = top
                c.setFont("Helvetica", 10)
                c.setFillColorRGB(*BLACK_RGB)
            c.drawString(left, y, line)
            y -= 0.45 * cm

    draw_section("Research Report", report)
    draw_section("Critic Feedback", feedback)

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer.getvalue()


# ----------------------------
# Header (Brand only — no logo file)
# ----------------------------
st.markdown(
    f"""
    <div class="ey-topglow">
        <div class="ey-brand">
            <div>
                <div class="ey-title">
                    <span>R</span><span class="ey-yellow">EY</span><span>search</span>
                </div>
                <div class="ey-subtitle">Intelligence &amp; Insights</div>
            </div>
        </div>
        <div class="ey-line"></div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ----------------------------
# Input + Run
# ----------------------------
st.markdown('<div class="ey-card">', unsafe_allow_html=True)

topic = st.text_input(
    "Research topic",
    placeholder="Type your topic and click Run…",
    label_visibility="collapsed",
)

btn_col1, btn_col2 = st.columns([0.22, 0.78], vertical_alignment="center")
with btn_col1:
    run_btn = st.button("Run", use_container_width=True)

st.markdown("</div>", unsafe_allow_html=True)
st.write("")


# ----------------------------
# Session state
# ----------------------------
if "result" not in st.session_state:
    st.session_state.result = None
if "last_topic" not in st.session_state:
    st.session_state.last_topic = ""


# ----------------------------
# Run pipeline
# ----------------------------
if run_btn:
    if not topic.strip():
        st.warning("Please enter a topic.")
    else:
        st.session_state.last_topic = topic.strip()

        with st.spinner("REYsearch is generating your report…"):
            prog = st.progress(0)
            for p in (20, 45, 70, 90):
                prog.progress(p)
                time.sleep(0.10)

            result = run_pipeline(st.session_state.last_topic)
            prog.progress(100)

        st.session_state.result = result


# ----------------------------
# Output: ONLY report + critic + downloads
# ----------------------------
if st.session_state.result:
    r = st.session_state.result
    report = r.get("report", "")
    feedback = r.get("feedback", "")

    tab_report, tab_critic, tab_download = st.tabs(["Report", "Critic", "Download"])

    with tab_report:
        st.markdown('<div class="ey-card">', unsafe_allow_html=True)
        if safe_str(report).strip():
            st.markdown(safe_str(report))
        else:
            st.info("No report generated.")
        st.markdown("</div>", unsafe_allow_html=True)

    with tab_critic:
        st.markdown('<div class="ey-card">', unsafe_allow_html=True)
        if safe_str(feedback).strip():
            st.markdown(safe_str(feedback))
        else:
            st.info("No critic feedback generated.")
        st.markdown("</div>", unsafe_allow_html=True)

    with tab_download:
        st.markdown('<div class="ey-card">', unsafe_allow_html=True)

        txt_data = make_txt_export(st.session_state.last_topic, report, feedback)
        pdf_data = make_pdf_bytes(st.session_state.last_topic, report, feedback)

        st.download_button(
            "Download PDF",
            data=pdf_data,
            file_name=f"REYsearch_{st.session_state.last_topic[:40].replace(' ', '_')}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

        st.download_button(
            "Download Text",
            data=txt_data.encode("utf-8"),
            file_name=f"REYsearch_{st.session_state.last_topic[:40].replace(' ', '_')}.txt",
            mime="text/plain",
            use_container_width=True,
        )

        st.markdown("</div>", unsafe_allow_html=True)

st.markdown('<div class="ey-footer">© REYsearch</div>', unsafe_allow_html=True)