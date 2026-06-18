from fastapi.testclient import TestClient
from api import app

client = TestClient(app)

def test_get_questions():
    response = client.get("/questions")
    assert response.status_code == 200
    data = response.json()
    assert "1" in data
    assert "question" in data["1"]
    assert "options" in data["1"]

def test_evaluate_assessment():
    submission = {
        "user_id": "test_mobile_user",
        "answers": {
            "1": 0, "2": 0, "3": 0, "4": 0, "5": 0,
            "6": 0, "7": 0, "8": 0, "9": 0, "10": 3
        }
    }
    response = client.post("/evaluate", json=submission)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "score" in data
    assert "risk_tier" in data
    assert "record_id" in data

def test_evaluate_missing_answers():
    submission = {
        "user_id": "test_mobile_user",
        "answers": {
            "1": 0
        }
    }
    response = client.post("/evaluate", json=submission)
    assert response.status_code == 400
    assert "Missing answers" in response.json()["detail"]

if __name__ == "__main__":
    # If we can't run with pytest due to missing dependencies in the env,
    # we might at least try to run it directly if TestClient is available.
    try:
        test_get_questions()
        print("test_get_questions passed")
        test_evaluate_assessment()
        print("test_evaluate_assessment passed")
        test_evaluate_missing_answers()
        print("test_evaluate_missing_answers passed")
        print("All tests passed!")
    except Exception as e:
        print(f"Tests failed or could not run: {e}")
