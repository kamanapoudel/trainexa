import streamlit as st

def show_trainer_view(questions_db, documents_db, courses_db, test_results_db):
    st.subheader("Trainer Dashboard")

    course_name = st.text_input("Create New Course")
    if st.button("Create Course"):
        courses_db.add({"name": course_name, "trainees": []})
        st.success("Course created!")

    all_courses = courses_db.getAll()
    selected_course = st.selectbox("Select a Course", [c["name"] for c in all_courses])

    st.subheader("Add Question")
    question = st.text_area("Question")
    expected_output = st.text_area("Expected Output")
    if st.button("Save Question"):
        questions_db.add({
            "course": selected_course,
            "question": question,
            "expected_output": expected_output
        })
        st.success("Question saved.")

    st.subheader("Upload Training Material")
    uploaded_file = st.file_uploader("Upload file", type=["pdf", "ppt", "pptx"])
    if uploaded_file:
        with open(f"uploads/{uploaded_file.name}", "wb") as f:
            f.write(uploaded_file.getbuffer())
        documents_db.add({
            "course": selected_course,
            "filename": uploaded_file.name,
            "path": f"uploads/{uploaded_file.name}"
        })
        st.success("File uploaded.")

    st.subheader("View Questions in Course")
    course_questions = questions_db.getByQuery({"course": selected_course})
    for i, q in enumerate(course_questions):
        st.markdown(f"**Q{i+1}:** {q['question']}")

    st.subheader("Assign Course to Trainee")
    trainee_username = st.text_input("Trainee Username to Assign")
    if st.button("Assign Course"):
        matched = courses_db.getByQuery({"name": selected_course})
        if matched:
            course = matched[0]
            if trainee_username not in course["trainees"]:
                course["trainees"].append(trainee_username)
                courses_db.updateById(course["id"], course)
                st.success(f"{selected_course} assigned to {trainee_username}")
            else:
                st.info(f"{trainee_username} already assigned to this course.")

    st.subheader("View Trainee Results")
    matched = courses_db.getByQuery({"name": selected_course})
    if matched:
        course = matched[0]
        if not course["trainees"]:
            st.info("No trainees assigned to this course.")
        else:
            trainee_selected = st.selectbox("Select a trainee", course["trainees"])
            results = test_results_db.getByQuery({
                "username": trainee_selected,
                "course": selected_course
            })
            if results:
                total = len(results)
                correct = sum(1 for r in results if r.get("score") == 1)
                final_score = results[0].get("final_score_percent", None)
                st.write(f"Completed {total} questions. Correct: {correct}/{total}")
                if final_score is not None:
                    st.success(f"Final Evaluation Score: {final_score}%")

                for r in results:
                    st.markdown(f"**Q:** {r['question']}")
                    st.code(r["code"], language="bash")
                    st.markdown(f"**Output:**\n```\n{r['output']}\n```")
                    st.markdown(f"**Score:** {'✅' if r['score'] else '❌'}")
            else:
                st.warning("No results for this trainee yet.")
