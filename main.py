import streamlit as st
from auth import authenticate_user, get_role
from docker_utils import create_docker_container
from db import init_databases
from trainee_view import show_trainee_view
from trainer_view import show_trainer_view
from admin_view import show_admin_view

dbs = init_databases()
test_results_db = dbs["test_results_db"]
questions_db = dbs["questions_db"]
documents_db = dbs["documents_db"]
users_db = dbs["users_db"]
courses_db = dbs["courses_db"]

st.title("Trainee Evaluation Platform")

if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login") and authenticate_user(username, password, users_db):
        st.session_state.authenticated = True
        st.session_state.username = username
        st.session_state.role = get_role(username, users_db)
        if st.session_state.role == "Trainee":
            st.session_state.container = create_docker_container()
    st.stop()

st.sidebar.write(f"Logged in as {st.session_state.username} ({st.session_state.role})")
if st.sidebar.button("Logout"):
    if st.session_state.role == "Trainee" and st.session_state.container:
        st.session_state.container.stop()
        st.session_state.container.remove()
    st.session_state.clear()
    st.rerun()

if st.session_state.role == "Trainee":
    show_trainee_view(questions_db, test_results_db, courses_db)
elif st.session_state.role == "Trainer":
    show_trainer_view(questions_db, documents_db, courses_db, test_results_db)
elif st.session_state.role == "Admin":
    show_admin_view(users_db)
