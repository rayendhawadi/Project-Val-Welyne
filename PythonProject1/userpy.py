import pandas as pd
import os
import streamlit as st

USER_DATA = "users.csv"

def init_user_data():
    if not os.path.exists(USER_DATA):
        df = pd.DataFrame(columns=["email", "password"])
        df.to_csv(USER_DATA, index=False)

def create_account():
    st.subheader("Créer un compte utilisateur")

    with st.form("signup_form"):
        email = st.text_input("Adresse e-mail")
        password = st.text_input("Mot de passe", type="password")
        submit = st.form_submit_button("Créer le compte")

        if submit:
            if email.strip() == "" or password.strip() == "":
                st.error("Veuillez remplir tous les champs.")
            else:
                users_df = pd.read_csv(USER_DATA)
                if email in users_df["email"].values:
                    st.warning("Ce compte existe déjà.")
                else:
                    new_user = pd.DataFrame([[email, password]], columns=["email", "password"])
                    users_df = pd.concat([users_df, new_user], ignore_index=True)
                    users_df.to_csv(USER_DATA, index=False)
                    st.success(f"Compte '{email}' créé avec succès !")

def check_login(email, password):
    init_user_data()
    users_df = pd.read_csv(USER_DATA)

    admin_email = "mbenarfa@welyne.com"
    admin_password = "*-/uXcwelyne"

    if email == admin_email and password == admin_password:
        return "admin"
    elif email in users_df["email"].values:
        user_password = users_df.loc[users_df["email"] == email, "password"].values[0]
        if password == user_password:
            return "user"
        else:
            return "wrong_password"
    else:
        return "not_found"





