import streamlit as st

from epds_data import QUESTIONS
from epds_engine import EPDSEngine
from storage import save_assessment

st.title("EPDS Assessment System")

# Wrap questionnaire processing inside a formal form block
with st.form("epds_form"):
    user_id = st.text_input("Phone Number (User ID)")

    answers = {}

    for q_num, q_data in QUESTIONS.items():
        st.subheader(f"Question {q_num}")
        choice = st.radio(
            q_data["question"],
            q_data["options"],
            index=None,
            key=f"q{q_num}"
        )

        if choice is None:
            answers[q_num] = None
        else:
            answers[q_num] = q_data["options"].index(choice)

    st.divider()
    submit_clicked = st.form_submit_button("Submit Assessment")

if submit_clicked:
    if not user_id:
        st.error("User ID (Phone Number) is required to save assessments.")
        st.stop()

    # Ensure all 10 answers are filled
    incomplete_questions = [q for q, val in answers.items() if val is None]
    if incomplete_questions:
        st.error(f"Please answer all questions before submitting. Missing: {incomplete_questions}")
        st.stop()

    engine = EPDSEngine()
    try:
        result = engine.evaluate(answers)

        # Build structured object payload matching Postgres schema intentions
        detailed_answers = {}
        for q_num, option_idx in answers.items():
            detailed_answers[str(q_num)] = {
                "index": option_idx,
                "text": QUESTIONS[q_num]["options"][option_idx]
            }

        record = save_assessment(user_id, detailed_answers, result)
        st.success("Assessment saved successfully to system storage!")

        st.write("## Results Summary")
        st.info(f"**Score:** {result.score} | **Risk Status:** {result.risk_tier}")
        st.write(result.message)

        if result.q10_override:
            st.error("⚠️ **CRITICAL FLAG:** Immediate clinical attention required.")

        with st.expander("View Saved Record Payload"):
            st.json(record)

    except Exception as e:
        st.error(f"An internal error occurred during calculation: {e}")