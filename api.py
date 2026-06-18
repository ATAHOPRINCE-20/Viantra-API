from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Optional, Any
from epds_data import QUESTIONS
from epds_engine import EPDSEngine
from storage import save_assessment

app = FastAPI(title="EPDS API")

# Enable CORS for mobile and web access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins, adjust for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = EPDSEngine()

@app.get("/")
def read_root():
    """Welcome message and basic API info."""
    return {
        "message": "Welcome to the EPDS API",
        "endpoints": {
            "/questions": "GET - Retrieve assessment questions",
            "/evaluate": "POST - Submit assessment for evaluation",
            "/docs": "Interactive API documentation (Swagger UI)"
        }
    }

class AssessmentSubmission(BaseModel):
    user_id: str
    answers: Dict[int, int]  # Question number -> Selected option index

@app.get("/questions")
def get_questions():
    """Returns the list of questions and their options."""
    return QUESTIONS

@app.post("/evaluate")
def evaluate_assessment(submission: AssessmentSubmission):
    """Evaluates the assessment and saves the result."""
    try:
        # Check if all 10 questions are answered
        if len(submission.answers) < 10:
            missing = [q for q in range(1, 11) if q not in submission.answers]
            raise HTTPException(status_code=400, detail=f"Missing answers for questions: {missing}")

        # Evaluate using the engine
        result = engine.evaluate(submission.answers)

        # Prepare detailed answers for storage (matching app.py logic)
        detailed_answers = {}
        for q_num, option_idx in submission.answers.items():
            detailed_answers[str(q_num)] = {
                "index": option_idx,
                "text": QUESTIONS[q_num]["options"][option_idx]
            }

        # Save the assessment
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
