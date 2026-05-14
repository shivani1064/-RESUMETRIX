import os
import logging
import tempfile
import datetime as dt
import streamlit as st

from utils.pdf_parser import (
    extract_text_from_pdf,
    PDFTooLargeError,
    PDFUnreadableError,
)
from utils.scorer import calculate_match, extract_skills
from utils.resume_generator import (
    create_pdf_resume,
    create_docx_resume,
)
from utils.ats_scorer import generate_ats_report
from utils.jd_redflags import detect_redflags
from utils.resume_honesty import analyze_honesty
from utils.optimal_resume_builder import build_jd_perfect_resume
from utils.ui_components import (
    inject_css,
    hero,
    stepper,
    score_ring,
    verdict_banner,
    skill_chips,
)


st.set_page_config(
    page_title="Resumetrix · AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()

logger = logging.getLogger("resume_analyser")
logging.basicConfig(level=logging.INFO)

# ── Session state ───────────────────────────────────────────────────────────
st.session_state.setdefault("step", 1)
st.session_state.setdefault("analysis", None)
st.session_state.setdefault("history", [])
st.session_state.setdefault("optimized_resume", None)
st.session_state.setdefault("resume_variant", "🎯 JD-Perfect (100% Match + 100% ATS)")

# Allow direct navigation via ?step=N (clicked from the stepper links).
_qp_step = st.query_params.get("step")
if _qp_step and str(_qp_step).isdigit():
    st.session_state.step = max(1, min(2, int(_qp_step)))


def goto(step: int):
    st.session_state.step = max(1, min(2, step))
    st.query_params["step"] = str(st.session_state.step)


def run_analysis(resume_text: str, job_description: str, contact_override: dict | None = None):
    score, matched = calculate_match(resume_text, job_description)
    ats = generate_ats_report(resume_text, job_description)
    job_skills = extract_skills(job_description)
    missing = list(job_skills - set(matched))

    redflags = detect_redflags(job_description)
    honesty = analyze_honesty(resume_text)

    analysis = {
        "resume_text": resume_text,
        "job_description": job_description,
        "match_score": score,
        "matched_skills": matched,
        "missing_skills": missing,
        "job_skills_total": len(job_skills),
        "ats": ats,
        "redflags": redflags,
        "honesty": honesty,
        "contact_override": contact_override or {},
        "timestamp": dt.datetime.now().strftime("%H:%M"),
    }
    st.session_state.analysis = analysis
    st.session_state.optimized_resume = None  # invalidate prior generation

    st.session_state.history.insert(
        0, {"time": analysis["timestamp"], "match": score, "ats": ats["total_score"]}
    )
    st.session_state.history = st.session_state.history[:5]


# ── Sidebar: inputs + history ───────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 📥 Inputs")

    uploaded_file = st.file_uploader("Resume (PDF)", type="pdf", key="resume_upload")
    if uploaded_file:
        st.caption(f"✓ {uploaded_file.name}")

    job_description = st.text_area(
        "Job description",
        placeholder="Paste the JD here…",
        height=180,
        key="jd_input",
    )
    if job_description:
        st.caption(f"✓ {len(job_description)} characters")

    analyze_clicked = st.button(
        "▶ Analyze", use_container_width=True, type="primary",
        disabled=not (uploaded_file and job_description),
    )

    with st.expander("👤 Contact override (optional)", expanded=False):
        st.caption(
            "Leave blank to auto-extract from the PDF. "
            "Fill any field to override (PDF text-extraction sometimes mangles emails)."
        )
        override_name     = st.text_input("Full name",  key="ov_name",     placeholder="e.g. Jane Doe")
        override_email    = st.text_input("Email",      key="ov_email",    placeholder="e.g. jane.doe@example.com")
        override_phone    = st.text_input("Phone",      key="ov_phone",    placeholder="e.g. +1 555 123 4567")
        override_linkedin = st.text_input("LinkedIn",   key="ov_linkedin", placeholder="e.g. linkedin.com/in/your-handle")
        override_github   = st.text_input("GitHub",     key="ov_github",   placeholder="e.g. github.com/your-handle")

    st.markdown("---")
    st.markdown("### 🕘 Recent runs")
    if not st.session_state.history:
        st.caption("No analyses yet.")
    else:
        for h in st.session_state.history:
            st.markdown(
                f'<div class="history-item"><span>{h["time"]}</span>'
                f'<span>Match {h["match"]}% · ATS {h["ats"]}</span></div>',
                unsafe_allow_html=True,
            )

# ── Run analysis when user clicks ───────────────────────────────────────────
if analyze_clicked:
    try:
        with st.spinner("Analyzing resume…"):
            resume_text = extract_text_from_pdf(uploaded_file)
            run_analysis(
                resume_text,
                job_description,
                contact_override={
                    "name":     override_name,
                    "email":    override_email,
                    "phone":    override_phone,
                    "linkedin": override_linkedin,
                    "github":   override_github,
                },
            )
            goto(1)
    except (PDFTooLargeError, PDFUnreadableError) as e:
        st.error(f"❌ {e}")
    except Exception:
        logger.exception("Analysis failed")
        st.error("❌ Something went wrong while analyzing. Please try a different PDF or JD.")

# ── Main area ───────────────────────────────────────────────────────────────
hero()

analysis = st.session_state.analysis

if not analysis:
    st.markdown(
        '<div class="card">'
        "<h3>Welcome 👋</h3>"
        "<p>Upload your resume PDF and paste a job description in the sidebar, "
        "then click <b>Analyze</b>. You'll move through two steps:</p>"
        "<ol><li><b>Analyze</b> — scorecard with match, ATS, red-flag and honesty checks</li>"
        "<li><b>Generate</b> — build and download a JD-perfect optimized resume</li></ol>"
        "</div>",
        unsafe_allow_html=True,
    )
    st.stop()

stepper(st.session_state.step)

# ── Step 1: Scorecard ───────────────────────────────────────────────────────
if st.session_state.step == 1:
    st.subheader("Step 1 · Analyze")

    c1, c2, c3 = st.columns(3)
    with c1:
        score_ring(analysis["match_score"], 100, "Match Score", suffix="%")
    with c2:
        score_ring(analysis["ats"]["total_score"], 100, "ATS Score")
    with c3:
        total = analysis["job_skills_total"] or 1
        score_ring(len(analysis["matched_skills"]), total, "Skills Matched")

    verdict_banner(analysis["match_score"], analysis["ats"]["total_score"])

    with st.expander(
        f"🔑 Keyword Analysis  ·  "
        f"{len(analysis['ats']['matched_keywords'])} matched · "
        f"{len(analysis['ats']['missing_keywords'])} missing",
        expanded=True,
    ):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**✅ Matched**")
            skill_chips(analysis["ats"]["matched_keywords"], "match")
        with col2:
            st.markdown("**❌ Missing**")
            skill_chips(analysis["ats"]["missing_keywords"], "missing")

    with st.expander("📊 ATS Breakdown", expanded=False):
        b = analysis["ats"]["breakdown"]
        for label, val, maxv in [
            ("Keyword Match", b["keyword_match"], 40),
            ("Formatting", b["formatting"], 20),
            ("Structure", b["structure"], 20),
            ("Readability", b["readability"], 20),
        ]:
            st.markdown(f"**{label}** — {val}/{maxv}")
            st.progress(val / maxv if maxv else 0)

        recs = analysis["ats"]["recommendations"]
        if recs:
            st.markdown("**💡 Recommendations**")
            for r in recs:
                st.write(f"- {r}")
        else:
            st.success("Your resume has excellent ATS compatibility.")

    rf = analysis["redflags"]
    rf_icon = {"green": "🟢", "amber": "🟡", "red": "🔴"}[rf["tone"]]
    with st.expander(
        f"🚩 JD Red-Flag Scan  ·  {rf_icon} {rf['verdict']}  ·  "
        f"{len(rf['flags'])} signal(s)",
        expanded=False,
    ):
        st.caption(
            "Unique to this tool: evaluates the *employer*, not just your fit. "
            "Most resume tools won't surface these because they sell to recruiters."
        )
        if not rf["flags"]:
            st.success("No common red-flag patterns detected in this job description.")
        else:
            sev_color = {"high": "#A41B36", "medium": "#8A6A00", "low": "#3B3F55"}
            for f in rf["flags"]:
                color = sev_color[f["severity"]]
                st.markdown(
                    f"**<span style='color:{color}'>● {f['severity'].upper()}</span>** "
                    f"&nbsp;·&nbsp; *{f['category']}* &nbsp;—&nbsp; **{f['label']}**",
                    unsafe_allow_html=True,
                )
                st.write(f"&nbsp;&nbsp;&nbsp;&nbsp;_Why it matters:_ {f['why']}", unsafe_allow_html=True)
                st.caption(f"Evidence: {f['evidence']}")
                st.markdown("")

    hon = analysis["honesty"]
    hon_icon = {"green": "🟢", "amber": "🟡", "red": "🔴"}[hon["tone"]]
    with st.expander(
        f"🔍 Resume Honesty Check  ·  {hon_icon} {hon['honesty_score']}/100  ·  "
        f"{hon['bullets_flagged']} of {hon['bullets_total']} bullet(s) flagged",
        expanded=False,
    ):
        st.caption(
            "Honest feedback most resume tools won't give: which bullets read as "
            "vague, unverifiable, or padded with buzzwords."
        )
        st.write(hon["verdict"])
        if hon["issues"]:
            for idx, item in enumerate(hon["issues"][:10], start=1):
                st.markdown(f"**{idx}. Original:** {item['bullet']}")
                for p in item["problems"]:
                    st.markdown(f"&nbsp;&nbsp;&nbsp;&nbsp;• {p}", unsafe_allow_html=True)
                st.success(f"**Suggested rewrite:** {item['rewrite']}")
            if len(hon["issues"]) > 10:
                st.caption(f"+{len(hon['issues']) - 10} more flagged bullet(s) not shown.")

            st.markdown("---")
            st.markdown("**📝 Modified resume — all rewrites applied**")
            st.caption(
                "Placeholders in [brackets] are where YOU plug in real numbers — "
                "the tool can strengthen verbs and remove fluff automatically, but only "
                "you know your actual impact."
            )
            st.text_area(
                "modified_resume_preview",
                hon["modified_resume"],
                height=320,
                label_visibility="collapsed",
            )
            st.download_button(
                "⬇️ Download modified resume (.txt)",
                hon["modified_resume"],
                file_name="Resume_with_honest_rewrites.txt",
                mime="text/plain",
                key="dl_modified_resume",
            )
        else:
            st.success("Every bullet has metrics and strong verbs. Well done.")

    st.markdown('<div class="footer-nav">', unsafe_allow_html=True)
    _, right = st.columns([6, 2])
    with right:
        st.button("Continue to Generate →", use_container_width=True,
                  type="primary", on_click=goto, args=(2,))
    st.markdown("</div>", unsafe_allow_html=True)

# ── Step 2: Generate & Export ───────────────────────────────────────────────
elif st.session_state.step == 2:
    st.subheader("Step 2 · Generate & Export")

    if st.session_state.optimized_resume is None:
        with st.spinner("Generating optimized resume…"):
            perfect = build_jd_perfect_resume(
                analysis["resume_text"],
                analysis["job_description"],
                contact_override=analysis.get("contact_override"),
            )
            st.session_state.optimized_resume = perfect["content"]
            st.session_state["_perfect_meta"] = perfect

    content = st.session_state.optimized_resume

    perfect_meta = st.session_state.get("_perfect_meta")
    if perfect_meta:
        m, a = perfect_meta["match_score"], perfect_meta["ats_score"]
        if m >= 100 and a >= 100:
            st.success(f"✅ Verified: Match {m}/100  ·  ATS {a}/100  ·  Ready to submit.")
        else:
            st.warning(
                f"Match {m}/100  ·  ATS {a}/100 — close but not perfect on this JD. "
                f"Breakdown: {perfect_meta['ats_breakdown']}"
            )
        for w in perfect_meta["warnings"]:
            st.warning(f"⚠️ {w}")

    preview_col, download_col = st.columns([2, 1])
    with preview_col:
        st.markdown("**👁️ Preview**")
        st.text_area("preview", content, height=420, label_visibility="collapsed")

    with download_col:
        st.markdown("**📥 Download**")

        def _build(suffix, builder):
            tmp = tempfile.NamedTemporaryFile(suffix=suffix, delete=False)
            tmp.close()
            try:
                builder(content, tmp.name)
                with open(tmp.name, "rb") as f:
                    return f.read()
            finally:
                try:
                    os.remove(tmp.name)
                except OSError:
                    pass

        pdf_bytes, docx_bytes = None, None
        try:
            pdf_bytes = _build(".pdf", create_pdf_resume)
        except Exception:
            logger.exception("PDF build failed")
            st.warning("PDF export unavailable.")

        try:
            docx_bytes = _build(".docx", create_docx_resume)
        except Exception:
            logger.exception("DOCX build failed")
            st.warning("Word export unavailable.")

        if pdf_bytes:
            st.download_button(
                "📄 PDF", pdf_bytes, "Optimized_Resume.pdf",
                mime="application/pdf", use_container_width=True, key="dl_pdf",
            )
        if docx_bytes:
            st.download_button(
                "📝 Word", docx_bytes, "Optimized_Resume.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True, key="dl_docx",
            )
        st.download_button(
            "📋 Text", content, "Optimized_Resume.txt",
            mime="text/plain", use_container_width=True, key="dl_txt",
        )
        st.caption("Files generated ✓")

    nav_l, _, nav_r = st.columns([2, 6, 2])
    with nav_l:
        st.button("← Back", use_container_width=True, on_click=goto, args=(1,))
    with nav_r:
        st.button("⟲ Start over", use_container_width=True, on_click=goto, args=(1,))
