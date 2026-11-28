"""الشكل العام: CSS، الشعار، وعناصر العرض."""
from pathlib import Path

import streamlit as st

from settings import APP_NAME

ASSETS = Path(__file__).parent / "assets"
LOGO_SVG = (ASSETS / "logo.svg").read_text(encoding="utf-8")

STATUS_COLORS = {  # (لون الخلفية، لون الحدود/النص)
    "pneumonia": ("#FDECEC", "#C0392B"),
    "normal": ("#E8F7EF", "#1E8E55"),
    "uncertain": ("#FFF6E0", "#B7791F"),
}


def inject_css(lang: str) -> None:
    rtl = """
    .block-container { direction: rtl; text-align: right; }
    .stTabs [data-baseweb="tab-list"] { direction: rtl; }
    """ if lang == "ar" else ""
    st.markdown(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap');
html, body, .stApp, .stMarkdown, button, label, p, li, h1, h2, h3, h4, input, textarea {{
    font-family: 'IBM Plex Sans Arabic', 'Segoe UI', Tahoma, sans-serif !important;
}}
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {{ display: none !important; }}
.block-container {{ max-width: 1100px; padding-top: 1.4rem; padding-bottom: 2rem; }}
{rtl}
.rs-brand {{ display: flex; align-items: center; gap: .8rem; }}
.rs-brand svg {{ width: 52px; height: 52px; flex: none; }}
.rs-brand .name {{ font-size: 1.5rem; font-weight: 700; color: #0B2545; line-height: 1.1; }}
.rs-brand .tag {{ font-size: .85rem; color: #4B6584; }}
.rs-hero {{
    margin: 1rem 0 1.2rem; padding: 1.6rem 1.8rem; border-radius: 20px;
    background: linear-gradient(120deg, #E3F4F4 0%, #E6F0FA 100%);
    border: 1px solid #D3E6EA;
}}
.rs-hero h1 {{ font-size: 1.7rem; margin: 0 0 .4rem; color: #0B2545; padding: 0; }}
.rs-hero p {{ margin: 0; color: #35516E; font-size: 1.02rem; line-height: 1.8; }}
.rs-card {{
    background: #fff; border: 1px solid #DCE7EE; border-radius: 16px;
    padding: 1.1rem 1.3rem; margin-bottom: 1rem; box-shadow: 0 1px 3px rgba(11,37,69,.05);
}}
.rs-step {{ font-weight: 700; color: #0E7C86; margin-bottom: .5rem; font-size: 1.05rem; }}
.rs-status {{ border-radius: 14px; padding: 1rem 1.2rem; border-inline-start: 6px solid; margin-bottom: 1rem; }}
.rs-status .title {{ font-size: 1.35rem; font-weight: 700; }}
.rs-status .desc {{ margin-top: .4rem; color: #243B53; line-height: 1.8; }}
.rs-bar-row {{ margin: .55rem 0; }}
.rs-bar-label {{ display: flex; justify-content: space-between; font-size: .92rem; margin-bottom: .2rem; }}
.rs-bar {{ height: 10px; background: #E6EDF3; border-radius: 99px; overflow: hidden; direction: ltr; }}
.rs-bar > span {{ display: block; height: 100%; border-radius: 99px; }}
.rs-warn {{
    background: #FFF8E6; border: 1px solid #F1DDA6; color: #6B4E00;
    border-radius: 12px; padding: .8rem 1rem; line-height: 1.8; font-size: .95rem; margin: .8rem 0;
}}
.rs-err {{
    background: #FDECEC; border: 1px solid #F3BFBA; color: #7A1F17;
    border-radius: 12px; padding: .8rem 1rem; line-height: 1.8; margin: .8rem 0;
}}
.rs-footer {{ text-align: center; color: #6B829A; font-size: .85rem; margin-top: 2rem; padding-top: 1rem; border-top: 1px solid #DCE7EE; }}
.rs-card ul {{ margin: .3rem 0 .6rem; padding-inline-start: 1.2rem; line-height: 1.9; }}
.stButton > button {{ border-radius: 12px; font-weight: 600; padding: .55rem 1.4rem; }}
</style>
""",
        unsafe_allow_html=True,
    )


def brand(tagline: str) -> None:
    st.markdown(
        f'<div class="rs-brand">{LOGO_SVG}<div><div class="name">{APP_NAME}</div>'
        f'<div class="tag">{tagline}</div></div></div>',
        unsafe_allow_html=True,
    )


def hero(title: str, text: str) -> None:
    st.markdown(f'<div class="rs-hero"><h1>{title}</h1><p>{text}</p></div>', unsafe_allow_html=True)


def status_card(status: str, title: str, desc: str) -> None:
    bg, fg = STATUS_COLORS[status]
    st.markdown(
        f'<div class="rs-status" style="background:{bg};border-color:{fg}">'
        f'<div class="title" style="color:{fg}">{title}</div><div class="desc">{desc}</div></div>',
        unsafe_allow_html=True,
    )


def prob_bars(rows) -> None:
    """rows = [(label, نسبة من 0 إلى 1, لون), ...]"""
    html = ""
    for label, value, color in rows:
        pct = max(0.0, min(1.0, value)) * 100
        html += (
            f'<div class="rs-bar-row"><div class="rs-bar-label"><span>{label}</span>'
            f'<b>{pct:.1f}%</b></div><div class="rs-bar"><span style="width:{pct:.1f}%;background:{color}"></span></div></div>'
        )
    st.markdown(html, unsafe_allow_html=True)


def notice(text: str, kind: str = "warn") -> None:
    cls = "rs-warn" if kind == "warn" else "rs-err"
    st.markdown(f'<div class="{cls}">{text}</div>', unsafe_allow_html=True)


def bullet_list(items) -> str:
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def footer(text: str) -> None:
    st.markdown(f'<div class="rs-footer">{text}</div>', unsafe_allow_html=True)
