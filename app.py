"""الموقع الرئيسي — شغّله بالأمر:  streamlit run app.py"""
import streamlit as st
from PIL import Image

import ui
from i18n import TEXTS
from image_check import check_xray
from inference import analyze, model_status
from medical_info import PNEUMONIA_INFO
from settings import APP_NAME

st.set_page_config(
    page_title=f"{APP_NAME} | Chest X-Ray Assistant",
    page_icon=Image.open(ui.ASSETS / "logo.png"),
    layout="wide",
)

# ---------------- الرأس + اللغة ----------------
col_brand, col_lang = st.columns([5, 2])
with col_lang:
    choice = st.radio("lang", ["العربية", "English"], horizontal=True, key="lang_choice", label_visibility="collapsed")
lang = "ar" if choice == "العربية" else "en"
t = TEXTS[lang]
ui.inject_css(lang)
with col_brand:
    ui.brand(t["tagline"])
ui.hero(t["hero_title"], t["hero_text"])

STATUS_BAR_COLOR = {"pneumonia": "#C0392B", "normal": "#1E8E55"}


def analyze_tab():
    state = model_status()
    if state == "missing":
        ui.notice(t["model_missing"], "err")
        return
    if state == "pointer":
        ui.notice(t["model_pointer"], "err")
        return

    left, right = st.columns(2, gap="large")

    with left:
        st.markdown(f'<div class="rs-step">{t["upload_title"]}</div>', unsafe_allow_html=True)
        st.caption(t["tips"])
        uploaded = st.file_uploader(t["upload_label"], type=["jpg", "jpeg", "png"], help=t["upload_help"])
        image = None
        file_key = None
        if uploaded is not None:
            try:
                image = Image.open(uploaded)
                image.load()
            except Exception:
                ui.notice(t["rejected"]["flat"], "err")
                image = None
            else:
                file_key = f"{uploaded.name}-{uploaded.size}"
                st.image(image, caption=t["uploaded_image"], use_container_width=True)
        run = st.button(t["analyze_btn"], type="primary", disabled=image is None)

    # نحفظ النتيجة في session_state عشان ما تختفيش لما تغيّر اللغة
    if run and image is not None:
        ok, reason = check_xray(image)
        if not ok:
            st.session_state["result"] = {"key": file_key, "rejected": reason}
        else:
            with st.spinner(t["analyzing"]):
                try:
                    res = analyze(image)
                except Exception:
                    st.session_state["result"] = {"key": file_key, "load_error": True}
                else:
                    st.session_state["result"] = {"key": file_key, **res}

    with right:
        st.markdown(f'<div class="rs-step">{t["result_title"]}</div>', unsafe_allow_html=True)
        result = st.session_state.get("result")
        if not result or result.get("key") != file_key or image is None:
            st.caption(t["result_wait"])
            return
        if result.get("load_error"):
            ui.notice(t["load_error"], "err")
            return
        if result.get("rejected"):
            ui.notice(f"<b>{t['rejected_title']}</b><br>{t['rejected'][result['rejected']]}", "err")
            return

        title, desc = t["status"][result["status"]]
        ui.status_card(result["status"], title, desc)
        st.markdown(f"**{t['prob_title']}**")
        ui.prob_bars([
            (t["p_pneumonia"], result["p_pneumonia"], STATUS_BAR_COLOR["pneumonia"]),
            (t["p_normal"], result["p_normal"], STATUS_BAR_COLOR["normal"]),
        ])
        ui.notice(t["disclaimer"])

    # معلومات عن المرض (بعرض الصفحة)
    if result and result.get("key") == file_key and image is not None and "status" in result:
        info = PNEUMONIA_INFO[lang]
        c1, c2 = st.columns(2, gap="large")
        with c1:
            st.markdown(
                f'<div class="rs-card"><div class="rs-step">{t["info_title"]}</div>'
                f'<p>{info["what"]}</p>{ui.bullet_list(info["symptoms"])}<p>{info["treatment"]}</p></div>',
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                f'<div class="rs-card"><div class="rs-step">{t["when_title"]}</div>'
                f'{ui.bullet_list(info["when"])}</div>',
                unsafe_allow_html=True,
            )


def about_tab():
    st.markdown(f'<div class="rs-card"><div class="rs-step">{t["about_title"]}</div><p>{t["about_intro"]}</p></div>', unsafe_allow_html=True)
    steps = "".join(f"<li>{s}</li>" for s in t["about_how"])
    st.markdown(
        f'<div class="rs-card"><div class="rs-step">{t["about_how_title"]}</div><ol style="line-height:1.9">{steps}</ol></div>',
        unsafe_allow_html=True,
    )
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown(f'<div class="rs-card"><div class="rs-step">{t["about_data_title"]}</div><p>{t["about_data"]}</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="rs-card"><div class="rs-step">{t["about_model_title"]}</div><p>{t["about_model"]}</p></div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="rs-card"><div class="rs-step">{t["about_limits_title"]}</div>{ui.bullet_list(t["about_limits"])}</div>',
        unsafe_allow_html=True,
    )
    ui.notice(t["disclaimer"])


tab1, tab2 = st.tabs([t["tab_analyze"], t["tab_about"]])
with tab1:
    analyze_tab()
with tab2:
    about_tab()

ui.footer(t["footer"])
