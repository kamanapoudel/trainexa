import streamlit as st

def show_admin_view(users_db):
    st.subheader("Admin Dashboard")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    role = st.selectbox("Role", ["Trainer", "Trainee"])

    if st.button("Add User"):
        users_db.add({
            "username": username,
            "password": password,
            "role": role
        })
        st.success("User added.")
