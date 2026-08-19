"""IT Incident Triage Assistant — an explainable local support prototype."""
from __future__ import annotations

from datetime import datetime
import streamlit as st

from triage_engine import triage

st.set_page_config(page_title="IT Incident Triage Assistant", page_icon="🛠️", layout="wide")

st.title("🛠️ IT Incident Triage Assistant")
st.caption("An explainable support prototype that classifies incidents, suggests safe first actions, and routes tickets to the right team.")
st.info("For a portfolio demonstration only. Do not enter passwords, one-time codes, customer payment details, or other confidential information.")

with st.form("triage-form"):
    description = st.text_area(
        "Describe the issue *",
        placeholder="Example: My laptop connects to Wi-Fi but I cannot access the company VPN from home.",
        height=150,
    )
    one, two = st.columns(2)
    with one:
        impact = st.selectbox("Who is affected?", ("One person", "A team", "Multiple sites"))
    with two:
        location = st.text_input("Location or working context", placeholder="e.g. Pretoria office, remote, branch site")
    submitted = st.form_submit_button("Triage incident", type="primary", use_container_width=True)

if submitted:
    if len(description.strip()) < 8:
        st.error("Please add a little more detail so the incident can be triaged.")
    else:
        result = triage(description, impact, location)
        st.subheader("Triage result")
        a, b, c = st.columns(3)
        a.metric("Category", result.category.name)
        b.metric("Priority", result.priority)
        c.metric("Classification confidence", f"{result.confidence}%")
        st.write(f"**Route to:** {result.category.team}")
        st.write(f"**Ticket summary:** {result.summary}")
        if result.matched_terms:
            st.caption("Matched terms: " + ", ".join(f"`{term}`" for term in result.matched_terms))
        if result.safety_note:
            st.error(result.safety_note)

        left, right = st.columns(2)
        with left:
            st.markdown("### Safe first actions")
            for number, step in enumerate(result.next_steps, 1):
                st.write(f"{number}. {step}")
        with right:
            st.markdown("### Questions for the ticket")
            for question in result.questions:
                st.write(f"- {question}")

        timestamp = datetime.now().strftime("%d %b %Y, %H:%M")
        ticket = f"""INCIDENT TRIAGE NOTE — {timestamp}\n\nCategory: {result.category.name}\nPriority: {result.priority}\nAssigned team: {result.category.team}\nSummary: {result.summary}\n\nUser description:\n{description.strip()}\n\nSuggested first actions:\n""" + "\n".join(f"- {step}" for step in result.next_steps)
        st.download_button("Download triage note", ticket, file_name="incident-triage-note.txt", mime="text/plain")
else:
    st.markdown("### How it works")
    st.write("The app scores clear incident keywords, chooses a support category, checks impact, and explains the suggested routing. It is intentionally transparent: no external AI service or user data collection.")
    st.markdown("### Try a safe demo")
    st.code("The VPN client says authentication failed. I am working from home and cannot access the shared drive.", language=None)

st.divider()
st.caption("Skills demonstrated: Python · Streamlit · explainable rule-based classification · incident prioritisation · secure-support guidance · testing")
