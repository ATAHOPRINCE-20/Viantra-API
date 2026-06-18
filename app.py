import streamlit as st

from epds_data import QUESTIONS
from epds_engine import EPDSEngine
from storage import save_assessment


st.title("EPDS Assessment System")

user_id = st.text_input("Phone Number")

answers = {}

# -----------------------------
# QUESTIONS UI
# -----------------------------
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

# -----------------------------
# SUBMIT
# -----------------------------
if st.button("Submit Assessment"):

    if not user_id:
        st.error("User ID is required")
        st.stop()

    engine = EPDSEngine()
    result = engine.evaluate(answers)

    # Prepare answers for storage (include text)
    detailed_answers = {}
    for q_num, option_idx in answers.items():
        if option_idx is not None:
            detailed_answers[str(q_num)] = {
                "index": option_idx,
                "text": QUESTIONS[int(q_num)]["options"][option_idx]
            }
        else:
            detailed_answers[str(q_num)] = None

    record = save_assessment(user_id, detailed_answers, result)

    st.success("Assessment saved successfully!")

    st.write("## Results")
    st.write(f"Score: {result.score}")
    st.write(f"Risk Tier: {result.risk_tier}")

    if result.q10_override:
        st.error("Q10: Immediate clinical attention required")

    st.write("## Stored Record")
    st.json(record)