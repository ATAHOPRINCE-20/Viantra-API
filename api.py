from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict
from epds_data import QUESTIONS
from epds_engine import EPDSEngine
from storage import save_assessment

app = FastAPI(title="EPDS API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = EPDSEngine()

class AssessmentSubmission(BaseModel):
    user_id: str
    answers: Dict[str, int]  # Outbound payload standardizes string keys ("1", "2") from JSON

@app.get("/")
def read_root():
    return {
        "message": "Welcome to the EPDS API",
        "endpoints": ["/questions", "/evaluate", "/docs"]
    }

@app.get("/questions")
def get_questions():
    return QUESTIONS

@app.post("/evaluate")
def evaluate_assessment(submission: AssessmentSubmission):
    try:
        # Cast incoming payload string dictionary keys safely to pure integers
        sanitized_answers = {}
        for k, v in submission.answers.items():
            try:
                sanitized_answers[int(k)] = v
            except ValueError:
                raise HTTPException(status_code=400, detail=f"Invalid non-integer question key received: '{k}'")

        if len(sanitized_answers) < 10:
            missing = [q for q in range(1, 11) if q not in sanitized_answers]
            raise HTTPException(status_code=400, detail=f"Missing answers for questions: {missing}")

        result = engine.evaluate(sanitized_answers)

        detailed_answers = {}
        for q_num, option_idx in sanitized_answers.items():
            detailed_answers[str(q_num)] = {
                "index": option_idx,
                "text": QUESTIONS[q_num]["options"][option_idx]
            }

        record = save_assessment(submission.user_id, detailed_answers, result)

        return {
            "status": "success",
            "score": result.score,
            "risk_tier": result.risk_tier,
            "q10_override": result.q10_override,
            "record_id": record["id"]
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)