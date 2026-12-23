import os, requests, streamlit as st
from notify import send_visit_alert

MODEL = "gemini-3.5-flash-lite"
st.set_page_config(page_title="AI Mock Interviewer", page_icon="🎤", layout="wide")
if "notified" not in st.session_state:
    send_visit_alert("AI Mock Interviewer")
    st.session_state["notified"] = True

st.markdown("<div style='background:linear-gradient(135deg,#9D174D,#312E81,#0F172A);border-radius:16px;padding:24px 30px;margin-bottom:18px;'><h1 style='margin:0;color:#F8FAFC;'>AI Mock Interviewer</h1><p style='margin:6px 0 0;color:#CBD5E1;'>Role-Specific Questions · Live Answer Scoring (0–10) · Ideal Model Answers</p></div>", unsafe_allow_html=True)

def ask(key, prompt):
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={key}",
        json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=35)
    r.raise_for_status()
    return r.json()["candidates"][0]["content"]["parts"][0]["text"]

with st.sidebar:
    st.header("Setup")
    key = st.text_input("Gemini API Key", value=os.getenv("GEMINI_API_KEY", ""), type="password")
    role = st.text_input("Target Role", value="AI / Machine Learning Intern")
    level = st.selectbox("Level", ["Beginner / Fresher", "Intermediate", "Advanced"])
    if st.button("Generate Question", type="primary", use_container_width=True):
        if not key: st.warning("Gemini API Key dalo!")
        else:
            with st.spinner("Preparing question..."):
                st.session_state["question"] = ask(key, f"Ask ONE crisp, realistic interview question for a {level} {role}. Output only the question.")

if "question" in st.session_state:
    st.info(f"**Interviewer:** {st.session_state['question']}")
    ans = st.text_area("Your Answer:", height=160, placeholder="Apna answer yahan likho...")
    if st.button("Evaluate My Answer", type="primary"):
        if not key: st.warning("Gemini API Key dalo!")
        elif not ans.strip(): st.warning("Pehle apna answer likho!")
        else:
            prompt = f"Evaluate this interview answer for a {level} {role}.\nQuestion: {st.session_state['question']}\nAnswer: {ans}\nGive:\n1. Score out of 10\n2. What was good\n3. What to improve\n4. A crisp ideal model answer"
            with st.spinner("Evaluating..."):
                st.markdown(ask(key, prompt))
else:
    st.info("Left sidebar me Role choose karke **Generate Question** dabao!")
