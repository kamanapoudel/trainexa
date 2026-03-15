import streamlit as st
from docker_utils import execute_code_in_docker
from llm_validator import validate_answer
from datetime import datetime
import time
import json


def calculate_score_percent(llm_response):
    try:
        data = json.loads(llm_response)
        answers = data.get("answers", [])
        total = len(answers)
        correct = sum(answer["score"] for answer in answers)
        score_percent = round((correct / total) * 100) if total else 0
        data["score_percent"] = score_percent
        return data
    except Exception as e:
        print("Error parsing LLM response:", e)
        return {"score_percent": 0, "answers": []}
    
def show_trainee_view(questions_db, test_results_db, courses_db):
    st.subheader("Your Assigned Courses")

    username = st.session_state.username
    assigned_courses = [c for c in courses_db.getAll() if username in c.get("trainees", [])]

    if not assigned_courses:
        st.info("No courses assigned to you yet.")
        return

    selected_course = st.selectbox("Select a course", [c["name"] for c in assigned_courses])
    questions = questions_db.getByQuery({"course": selected_course})

    if not questions:
        st.warning("No questions available for this course.")
        return

    previous_results = test_results_db.getByQuery({
        "username": username,
        "course": selected_course
    })

    already_completed = len(previous_results) == len(questions)
    if already_completed:
        st.success("✅ You have already completed this course.")
        score = previous_results[0].get("final_score_percent")
        if score is not None:
            st.info(f"Your final score was: **{score}%**")
        return

    # Store answers
    if "answers" not in st.session_state:
        st.session_state.answers = []

    current_index = len(st.session_state.answers)
    if current_index >= len(questions):
        st.success("All questions answered! Submitting for evaluation...")
        
        # Bundle all Q&A for validation
        evaluation_prompt = "Evaluate the following trainee answers and return a score percentage.\n"
        evaluation_prompt += "Reply with a JSON: { \"score_percent\": number, \"answers\": [ { \"question\": ..., \"score\": 0 or 1 }, ... ] }\n\n"

        for ans in st.session_state.answers:
            evaluation_prompt += (
                f"Question: {ans['question']}\n"
                f"Expected Output: {ans['expected_output']}\n"
                f"User Code: {ans['code']}\n"
                f"Actual Output: {ans['output']}\n\n"
            )

        # Validate
        llm_response = validate_answer("Batch evaluation", "", "", evaluation_prompt)
        try:
            eval_data = json.loads(llm_response)
            final_score = calculate_score_percent(llm_response)
            # Save results
            for idx, item in enumerate(eval_data.get("answers", [])):
                base = st.session_state.answers[idx]
                test_results_db.add({
                    "username": username,
                    "course": selected_course,
                    "question": base["question"],
                    "code": base["code"],
                    "output": base["output"],
                    "score": item.get("score", 0),
                    "final_score_percent": final_score.get("score_percent"),
                    "timestamp": datetime.now().isoformat()
                })

            st.success(f"✅ Final Score: {final_score.get("score_percent")}%")
        except Exception as e:
            st.error("Evaluation failed. Invalid LLM response.")
            st.code(llm_response)

        del st.session_state.answers
        return

    # Current question
    current_q = questions[current_index]
    st.markdown(f"### Question {current_index + 1}/{len(questions)}")
    st.markdown(current_q["question"])
    code_input = st.text_area("Enter your code or command")

    if "start_time" not in st.session_state:
        st.session_state.start_time = time.time()

    elapsed = int(time.time() - st.session_state.start_time)
    st.info(f"⏱ Time elapsed: {elapsed} seconds")

    if st.button("Submit"):
        output = execute_code_in_docker(st.session_state.container, code_input)
        st.code(output, language="bash")

        st.session_state.answers.append({
            "question": current_q["question"],
            "expected_output": current_q["expected_output"],
            "code": code_input,
            "output": output,
            "time_taken_sec": elapsed
        })

        del st.session_state.start_time
        st.rerun()
