import os
import time
import joblib
import streamlit as st
from pypdf import PdfReader
from dotenv import load_dotenv
from google import genai
from fpdf import FPDF
from datetime import date

load_dotenv()
client = genai.Client()

MODEL = "gemini-3.8-flash"  # change here if Google renames the model


def ask_ai(prompt, tries=3):
    for attempt in range(tries):
        try:
            return client.models.generate_content(model=MODEL, contents=prompt).text
        except Exception as e:
            busy = "503" in str(e) or "UNAVAILABLE" in str(e)
            if busy and attempt < tries - 1:
                time.sleep(5 * (attempt + 1))
            else:
                raise


@st.cache_resource
def load_role_model():
    if os.path.exists("role_model.joblib"):
        return joblib.load("role_model.joblib")
    return None


def predict_roles(resume_text):
    model = load_role_model()
    if model is None:
        return []
    probs = model.predict_proba([resume_text])[0]
    ranked = sorted(zip(model.classes_, probs), key=lambda p: -p[1])[:3]
    return [(str(r), float(p)) for r, p in ranked]
def detect_skills(resume_text):
    model = load_role_model()
    if model is None:
        return []
    vec = model.steps[0][1]
    row = vec.transform([resume_text])
    names = vec.get_feature_names_out()
    return sorted(names[i] for i in row.nonzero()[1])

ROLES = [
    "Python Developer",
    "Web Developer",
    "Data Analyst",
    "AI/ML Engineer",
    "Software Tester (QA)",
    "Cloud / DevOps Engineer",
]

st.set_page_config(page_title="Career Mentor", page_icon="🎓", layout="wide")


# ---------- PDF helpers ----------
def clean(text):
    swaps = {"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-",
             "—": "-", "•": "-", "…": "...", "→": "->", "\u00a0": " "}
    for old, new in swaps.items():
        text = text.replace(old, new)
    return text.encode("latin-1", "ignore").decode("latin-1")


def make_pdf(advice, role, level, weeks):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(0, 12, "Career Mentor Report", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, clean(f"Target role: {role}  |  Level: {level}  |  Plan: {weeks} weeks"),
             new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, date.today().strftime("%d %B %Y"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    for raw in advice.split("\n"):
        line = clean(raw).strip()
        if not line:
            pdf.ln(3)
            continue
        is_heading = line.startswith("#")
        line = line.replace("**", "").replace("`", "").lstrip("#").strip()
        if line.startswith("* "):
            line = "- " + line[2:]
        if is_heading:
            pdf.ln(2)
            pdf.set_font("Helvetica", "B", 13)
        else:
            pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(0, 6, line, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(4)
    pdf.set_font("Helvetica", "I", 9)
    pdf.multi_cell(0, 5, "AI-generated advice. Please verify courses, links and "
                         "claims before relying on them.", new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())


# ---------- Sidebar (inputs) ----------
with st.sidebar:
    st.header("Your details")
    uploaded_file = st.file_uploader("Upload your resume (PDF)", type="pdf")

    role_choice = st.selectbox("Target job", ROLES + ["Other (type your own)"])
    custom_role = ""
    if role_choice.startswith("Other"):
        custom_role = st.text_input("Type your target job")

    level = st.selectbox("Your level", ["Fresher", "0-1 years experience", "1-3 years experience"])
    weeks = st.select_slider("Plan length (weeks)", options=[4, 8, 12], value=12)
    hours = st.slider("Study hours per week", 3, 30, 10)

    run = st.button("Get my career plan", type="primary")

    st.caption("Your resume text is sent to Google's Gemini API to generate advice.")

# ---------- Main page ----------
st.title("🎓 Career Mentor")
st.caption("Upload your resume, pick a target job, and get a skill gap report with a personal study plan.")

if run:
    role = custom_role.strip() if role_choice.startswith("Other") else role_choice

    if uploaded_file is None:
        st.warning("Please upload your resume in the sidebar first.")
    elif not role:
        st.warning("Please type your target job.")
    else:
        reader = PdfReader(uploaded_file)
        resume_text = ""
        for page in reader.pages:
            resume_text += (page.extract_text() or "") + "\n"

        if len(resume_text.strip()) < 50:
            st.error("I couldn't read text from this PDF. It may be a scanned image. "
                     "Please upload a text-based PDF.")
        else:
            prompt = (
                "You are a career mentor for Indian BCA graduates. "
                "Be specific, honest and realistic. "
                "Use markdown headings (##) for these three sections: "
                "1) Skills found in the resume, "
                "2) Skills missing for the target job, "
                f"3) A {weeks}-week study plan for someone who can study "
                f"{hours} hours per week, with free resources. "
                "Only mention resources you are confident exist. If you are "
                "not sure about a link, name the resource without a link.\n\n"
                f"Candidate level: {level}\n"
                f"Target job: {role}\n\n"
                f"Resume:\n{resume_text}"
            )
            try:
                with st.spinner("Your mentor is thinking... (may retry if the AI is busy)"):
                    advice_text = ask_ai(prompt)
                st.session_state["advice"] = advice_text
                st.session_state["meta"] = (role, level, weeks)
                st.session_state["found_skills"] = detect_skills(resume_text)
                try:
                    st.session_state["roles"] = predict_roles(resume_text)
                except Exception:
                    st.session_state["roles"] = []
            except Exception as e:
                st.error("Something went wrong while contacting the AI. "
                         "If it says 'quota' or '429', wait a minute and try again. "
                         "If it says 'model not found', update the MODEL name at the top of app.py.")
                st.caption(f"Details: {e}")

if "advice" in st.session_state and "meta" in st.session_state:
    role, level, weeks = st.session_state["meta"]
    st.subheader(f"Your plan: {role}")
    roles = st.session_state.get("roles", [])
    if roles:
        st.markdown("**Best-fit roles from the trained model (based on skills in your resume):**")
        for r, p in roles:
         st.progress(p, text=f"{r}: {round(p * 100)}%")
        found = st.session_state.get("found_skills", [])
        if found:
            st.caption("Skills the model detected: " + ", ".join(found))
    st.markdown(st.session_state["advice"])

    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            "Download as PDF",
            data=make_pdf(st.session_state["advice"], role, level, weeks),
            file_name="career_plan.pdf",
            mime="application/pdf",
        )
    with col2:
        st.download_button(
            "Download as text",
            data=st.session_state["advice"],
            file_name="career_plan.txt",
            mime="text/plain",
        )
    st.caption("AI-generated advice. Verify courses, links and claims before relying on them.")
else:
    st.subheader("How it works")
    c1, c2, c3 = st.columns(3)
    with c1:
        with st.container(border=True):
            st.markdown("**1. Upload**\n\nAdd your resume as a PDF in the sidebar.")
    with c2:
        with st.container(border=True):
            st.markdown("**2. Choose**\n\nPick or type your target job, level and study time.")
    with c3:
        with st.container(border=True):
            st.markdown("**3. Get your plan**\n\nSee your skill gaps and download a PDF roadmap.")