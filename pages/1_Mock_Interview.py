import re
import time
import streamlit as st
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()

MODEL = "gemini-3.8-flash"  # change here if Google renames the model
NUM_QUESTIONS = 5
ROLES = [
    "Python Developer",
    "Web Developer",
    "Data Analyst",
    "AI/ML Engineer",
    "Software Tester (QA)",
    "Cloud / DevOps Engineer",
    "Java / .NET Developer",
]

st.set_page_config(page_title="Mock Interview", page_icon="🎤", layout="wide")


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


with st.sidebar:
    st.header("Interview setup")
    role_choice = st.selectbox("Target job", ROLES + ["Other (type your own)"])
    role = role_choice
    if role_choice.startswith("Other"):
        role = st.text_input("Type your target job")
    level = st.selectbox("Your level", ["Fresher", "0-1 years experience", "1-3 years experience"])
    start = st.button("Start interview", type="primary")

st.title("🎤 Mock Interview")
st.caption("Get 5 interview questions for your target job, type your answers, and receive honest feedback.")

if start:
    if not role.strip():
        st.warning("Please type your target job.")
    else:
        prompt = (
            f"Create exactly {NUM_QUESTIONS} interview questions for a {level} "
            f"applying for a {role} job in India. Mix technical and practical "
            "questions, from easy to harder. Reply with only the questions, "
            "one per line, numbered. No other text."
        )
        try:
            with st.spinner("Preparing your questions..."):
                text = ask_ai(prompt)
            lines = [re.sub(r"^\s*(\d+[\.\)]|[-*])\s*", "", l).strip()
                     for l in text.split("\n") if l.strip()]
            st.session_state["questions"] = lines[:NUM_QUESTIONS]
            st.session_state["iv_role"] = role.strip()
            st.session_state.pop("feedback", None)
            for i in range(NUM_QUESTIONS):
                st.session_state.pop(f"answer_{i}", None)
        except Exception as e:
            st.error("Something went wrong while contacting the AI. Wait a minute and try again.")
            st.caption(f"Details: {e}")

if "questions" in st.session_state:
    questions = st.session_state["questions"]
    st.subheader(f"Interview for: {st.session_state['iv_role']}")

    for i, q in enumerate(questions):
        st.markdown(f"**Q{i + 1}. {q}**")
        st.text_area("Your answer", key=f"answer_{i}", height=120,
                     label_visibility="collapsed", placeholder="Type your answer here...")

    if st.button("Get feedback"):
        answers = [st.session_state.get(f"answer_{i}", "").strip() for i in range(len(questions))]
        if not any(answers):
            st.warning("Please answer at least one question.")
        else:
            qa = ""
            for i, q in enumerate(questions):
                qa += f"Question {i + 1}: {q}\nAnswer: {answers[i] or '(not answered)'}\n\n"
            prompt = (
                f"You are a strict but kind interviewer for a {st.session_state['iv_role']} job. "
                "For each question below, give: a score out of 10, what was good, "
                "what to improve, and a short example of a strong answer. "
                "If a question was not answered, say so and give the score 0. "
                "At the end, give an overall score out of 10 and the top 3 topics "
                "to practice. Be honest, specific and simple.\n\n" + qa
            )
            try:
                with st.spinner("Your interviewer is reviewing your answers..."):
                    st.session_state["feedback"] = ask_ai(prompt)
            except Exception as e:
                st.error("Something went wrong while contacting the AI. Wait a minute and try again.")
                st.caption(f"Details: {e}")

if "feedback" in st.session_state:
    st.subheader("Your feedback")
    st.markdown(st.session_state["feedback"])
    st.caption("AI-generated feedback. Use it as a guide, not as a final judgment.")

if "questions" not in st.session_state:
    st.info("Choose your target job in the sidebar and click **Start interview**.")