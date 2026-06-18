from dataclasses import dataclass

print("ENGINE LOADED: NEW VERSION ACTIVE")

@dataclass
class EPDSResult:
    score: int
    risk_tier: str
    q10_override: bool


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
    10: [3, 2, 1, 0],
}


class EPDSEngine:

    def calculate_score(self, answers):

        total = 0

        for q_num, selected_option in answers.items():

            q_num = int(q_num)

            if selected_option is None:
                raise ValueError(f"Missing answer for question {q_num}")

            try:
                score = SCORING_MAP[q_num][selected_option]
            except Exception as e:
                raise ValueError(
                    f"Scoring failed for Q{q_num} with option {selected_option}: {e}"
                )

            total += score

        return total

    def determine_risk(self, score: int, q10: int):

        # Q10 SELF-HARM OVERRIDE
        if q10 < 3:
            return "HIGH_RISK", True

        if score <= 8:
            return "ROUTINE_CARE", False

        if score <= 12:
            return "MONITOR_RESOURCE", False

        return "HIGH_RISK", False

    def evaluate(self, answers: dict) -> EPDSResult:

        score = self.calculate_score(answers)
        risk, override = self.determine_risk(score, answers[10])

        return EPDSResult(
            score=score,
            risk_tier=risk,
            q10_override=override
        )