from dataclasses import dataclass

print("ENGINE LOADED: PRODUCTION CONFIG ACTIVE")

@dataclass
class EPDSResult:
    score: int
    q10_score: int
    database_key: str
    risk_tier: str
    q10_override: bool
    dashboard_priority: str
    bypass_queue_delay: bool
    message: str

# Official EPDS Matrix Scoring Mapping
# Index chosen (0-3) maps to clinical points
SCORING_MAP = {
    1: [0, 1, 2, 3],
    2: [0, 1, 2, 3],
    3: [3, 2, 1, 0],
    4: [0, 1, 2, 3],
    5: [3, 2, 1, 0],
    6: [3, 2, 1, 0],
    7: [3, 2, 1, 0],
    8: [3, 2, 1, 0],
    9: [3, 2, 1, 0],
    10: [3, 2, 1, 0],  # Index 0 = 3 pts (Crisis), Index 3 = 0 pts (Never)
}

class EPDSEngine:

    def calculate_score(self, answers: dict) -> tuple[int, int]:
        """Calculates total score and isolates Q10 mapped score."""
        total = 0
        q10_score = 0

        for q_key, selected_option in answers.items():
            q_num = int(q_key)

            if selected_option is None:
                raise ValueError(f"Missing answer for question {q_num}")

            try:
                score = SCORING_MAP[q_num][selected_option]
            except (KeyError, IndexError) as e:
                raise ValueError(
                    f"Scoring failed for Q{q_num} with option index {selected_option}: {e}"
                )

            total += score
            if q_num == 10:
                q10_score = score

        return total, q10_score

    def evaluate(self, answers: dict) -> EPDSResult:
        score, q10_score = self.calculate_score(answers)

        # -----------------------------------------------------------------
        # CASE 4: The Critical Crisis Path (Q10 Override)
        # Trigger: Q10 score is greater than 0 (Any total score)
        # -----------------------------------------------------------------
        if q10_score > 0:
            return EPDSResult(
                score=score,
                q10_score=q10_score,
                database_key="PPD_CRISIS_OVERRIDE",
                risk_tier="CRITICAL_CRISIS",
                q10_override=True,
                dashboard_priority="P0_CRITICAL",
                bypass_queue_delay=True,
                message=(
                    "Mama, thank you for being honest with us. We see that you are experiencing intense, "
                    "dangerous pain right now, and your thoughts are turning toward wanting to harm yourself. "
                    "Please stay right where you are. We are holding your hand. This is an immediate medical emergency, "
                    "and your safety is all that matters. We have sent an instant priority alert to our emergency "
                    "clinical response team. Please tap the red button below to call our 24/7 crisis counselor immediately, "
                    "or tap to connect with an emergency midwife at Kawempe Referral Hospital. Help is here right now."
                )
            )

        # -----------------------------------------------------------------
        # CASE 1: Low Risk / Normal Range
        # -----------------------------------------------------------------
        if 0 <= score <= 8:
            return EPDSResult(
                score=score,
                q10_score=q10_score,
                database_key="PPD_LOW_01",
                risk_tier="LOW_RISK",
                q10_override=False,
                dashboard_priority="P3_LOW",
                bypass_queue_delay=False,
                message=(
                    "Hello Mama! Thank you for sharing how you feel. Your score shows you are adjusting beautifully "
                    "to your postpartum journey. It is completely normal to have tiring days, but your emotional health "
                    "is strong right now. Keep resting when the baby rests and lean on your family or village support system. "
                    "We are here with you every step of the way!"
                )
            )

        # -----------------------------------------------------------------
        # CASE 2: Mild / Moderate Risk Range
        # -----------------------------------------------------------------
        if 9 <= score <= 12:
            return EPDSResult(
                score=score,
                q10_score=q10_score,
                database_key="PPD_MODERATE_01",
                risk_tier="MODERATE_RISK",
                q10_override=False,
                dashboard_priority="P2_ROUTINE",
                bypass_queue_delay=False,
                message=(
                    "Hello Mama. Thank you for completing these questions. Your answers show that you are feeling "
                    "quite overwhelmed and anxious right now. Please know that you are not alone, and many new mothers "
                    "experience this heavy feeling. This week, try to ask someone you trust to hold the baby for just "
                    "30 minutes so you can rest. We want to support you. A village health worker will send you a text "
                    "message tomorrow just to check in on you. If you feel much worse before then, please press the green "
                    "'Call Doctor' button in your app immediately."
                )
            )

        # -----------------------------------------------------------------
        # CASE 3: High Risk / Severe Depression Range (score 13-30)
        # -----------------------------------------------------------------
        return EPDSResult(
            score=score,
            q10_score=q10_score,
            database_key="PPD_HIGH_01",
            risk_tier="HIGH_RISK",
            q10_override=False,
            dashboard_priority="P1_URGENT",
            bypass_queue_delay=False,
            message=(
                "Hello Mama. Thank you for trusting us with your answers. They show that you are carrying an "
                "incredibly heavy emotional burden right now, and you are likely experiencing clinical postpartum "
                "exhaustion or depression. Please listen to us: this is not your fault, and it does not make you a bad "
                "mother. Your body and mind have been through a massive change. We have placed your file at the top of "
                "our clinical review queue. Within the next 2 hours, a dedicated midwife from our partner hospital will "
                "call you from a private number to talk, listen, and support you. You do not have to carry this alone."
            )
        )