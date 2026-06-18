import random
from epds_data import QUESTIONS
from epds_engine import EPDSEngine
from storage import save_assessment

def run_automation_tests(num_users=10):
    engine = EPDSEngine()
    
    print(f"Starting automation tests for {num_users} users...\n")
    
    for i in range(1, num_users + 1):
        user_id = f"test_user_{i:03d}"
        
        # Generate random answers for 10 questions (values 0-3)
        # Note: In our system, answers are passed to engine as indices
        answers = {q: random.randint(0, 3) for q in range(1, 11)}
        
        print(f"User: {user_id}")
        print(f"  Answers: {answers}")
        
        try:
            # Evaluate the assessment
            result = engine.evaluate(answers)
            print(f"  Score: {result.score}")
            print(f"  Risk Tier: {result.risk_tier}")
            print(f"  Q10 Override: {result.q10_override}")
            
            # Prepare detailed answers for storage
            detailed_answers = {}
            for q_num, option_idx in answers.items():
                detailed_answers[str(q_num)] = {
                    "index": option_idx,
                    "text": QUESTIONS[q_num]["options"][option_idx]
                }

            # Save the assessment
            record = save_assessment(user_id, detailed_answers, result)
            print(f"  Status: SUCCESS - Record ID {record['id']}")
            
        except Exception as e:
            print(f"  Status: FAILED - Error: {e}")
            import traceback
            traceback.print_exc()
            
        print("-" * 40)

if __name__ == "__main__":
    # Seed for reproducibility if needed, or leave random
    # random.seed(42) 
    run_automation_tests(10)
