
from user_login_info import *

import streamlit as st

# User Login/Signup

supabase_url = "REMOVED_SUPABASE_URL"
supabase_anon_key = "REMOVED_SUPABASE_KEY"

user_login = UserLogin(supabase_url, supabase_anon_key)

# Streamlit UI
st.title("Welcome to MeritoBuddy AI")

menu = st.sidebar.selectbox("Menu", ["Login", "Sign Up"])

if menu == "Sign Up":
    st.subheader("Create an Account")
    new_user = st.text_input("Username")
    new_password = st.text_input("Password", type="password")
    if st.button("Sign Up"):
        result = user_login.create_user(new_user, new_password)
        if result is True:
            st.success("User created successfully!")
        elif result is False:
            st.error("Username already exists.")
        else:
            st.error("Error creating user. Please try again.")

elif menu == "Login":
    st.subheader("Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        if user_login.login_user(username, password):
            st.success("Logged in successfully!")
        else:
            st.error("Invalid username or password.")