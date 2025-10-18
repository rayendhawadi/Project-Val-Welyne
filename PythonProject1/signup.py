import streamlit as st
import re
from db_config import create_connection


def is_valid_email(email):
    return re.match(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$", email)


def page_signup():
    st.markdown('<div class="login-container">', unsafe_allow_html=True)
    st.markdown('<h1 class="login-title">Créer un compte</h1>', unsafe_allow_html=True)
    st.title("Créer un compte")
    with st.form("signup_form"):
        email = st.text_input("Nouvelle adresse email")
        password = st.text_input("Nouveau mot de passe", type="password")
        confirm = st.text_input("Confirmer mot de passe", type="password")

        if st.form_submit_button("Enregistrer le compte"):
            if not email.strip():
                st.error("Veuillez saisir un email.")
            elif not is_valid_email(email):
                st.error("Adresse email invalide.")
            elif password != confirm:
                st.error("Les mots de passe ne correspondent pas.")
            else:
                try:
                    conn = create_connection()
                    if conn:
                        cursor = conn.cursor()
                        cursor.execute("SELECT email FROM user WHERE email = %s", (email,))
                        if cursor.fetchone():
                            st.error("Ce compte existe déjà.")
                        else:
                            cursor.execute(
                                "INSERT INTO user (email, password) VALUES (%s, %s)",
                                (email, password)
                            )
                            conn.commit()
                            st.success("Compte créé avec succès!")

                except Exception as e:
                    st.error(f"Erreur lors de la création du compte: {e}")
                finally:
                    if conn and conn.is_connected():
                        cursor.close()
                        conn.close()

    if st.button("Retour à la connexion"):
        st.session_state.page = "login"
        st.rerun()