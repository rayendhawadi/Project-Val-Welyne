import streamlit as st
from utilisateur import page_user
from admin import page_admin
from signup import page_signup
from db_config import create_connection

# Initialisation session
if "page" not in st.session_state:
    st.session_state.page = "login"
if "reset_step" not in st.session_state:
    st.session_state.reset_step = None
if "reset_email" not in st.session_state:
    st.session_state.reset_email = ""


def check_credentials(email, password):
    ADMIN_CREDS = {
        "email": "mbenarfa@welyne.com",
        "password": "*-/uXcwelyne"
    }

    if email == ADMIN_CREDS["email"]:
        return "admin" if password == ADMIN_CREDS["password"] else "wrong_password"

    try:
        conn = create_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT password FROM user WHERE email = %s", (email,))
            user = cursor.fetchone()

            if user:
                return "user" if user["password"] == password else "wrong_password"
            return "not_found"
    except Exception as e:
        st.error(f"Erreur DB: {e}")
        return "error"
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()


def page_login():
    st.markdown("""
    <style>
    /* Bloquer scroll vertical et horizontal */
    body, .stApp {
        overflow: hidden !important;
    }

    /* Nouvel arrière-plan - Valorisation d'entreprise */
    .stApp {
        background-image: url('https://images.unsplash.com/photo-1454165804606-c3d57bc86b40?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=2070&q=80');
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }

    .login-container {
        max-width: 400px;
        margin: 8% auto;
        background: rgba(0, 0, 0, 0.7);
        border-radius: 20px;
        padding: 3rem 2rem;
        color: white;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
        backdrop-filter: blur(8px);
        -webkit-backup-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }

    .login-title {
        text-align: center;
        font-size: 28px;
        margin-bottom: 30px;
        font-weight: bold;
        color: #ffffff;
    }

    input[type="text"], input[type="password"] {
        background-color: rgba(255, 255, 255, 0.9) !important;
        color: #333 !important;
        border: 1px solid #ddd !important;
        padding: 12px 15px !important;
        border-radius: 10px !important;
        margin-bottom: 15px !important;
    }

    ::placeholder {
        color: #666 !important;
        opacity: 1 !important;
    }

    .stButton>button {
        background-color: #166088 !important;
        color: white !important;
        border: none !important;
        padding: 12px !important;
        width: 100% !important;
        border-radius: 10px !important;
        font-weight: bold !important;
        margin-top: 15px !important;
        transition: all 0.3s ease !important;
    }

    .stButton>button:hover {
        background-color: #0d4b6e !important;
        transform: translateY(-2px);
    }

    .extra-links {
        display: flex;
        justify-content: space-between;
        margin-top: 20px;
    }

    .extra-links button {
        background: none !important;
        border: none !important;
        color: #4fc3f7 !important;
        cursor: pointer !important;
        font-size: 14px !important;
        padding: 5px 0 !important;
        transition: color 0.3s ease !important;
    }

    .extra-links button:hover {
        color: #8bd8f8 !important;
        text-decoration: underline !important;
    }

    .brand-footer {
        text-align: center;
        margin-top: 30px;
        color: rgba(255,255,255,0.7);
        font-size: 12px;
    }
    </style>

    <div class="login-container">
        <div class="login-title">VALORISATION D'ENTREPRISE</div>
    """, unsafe_allow_html=True)

    email = st.text_input("Email", key="login_email", label_visibility="collapsed", placeholder="Email professionnel")
    password = st.text_input("Mot de passe", type="password", key="login_pw", label_visibility="collapsed", placeholder="••••••••")

    if st.button("Accéder au portail", key="login_btn"):
        auth_status = check_credentials(email, password)

        if auth_status == "admin":
            st.session_state.page = "admin"
            st.rerun()
        elif auth_status == "user":
            st.session_state.page = "user"
            st.rerun()
        elif auth_status == "wrong_password":
            st.error("Identifiants incorrects")
        else:
            st.warning("Compte non trouvé")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Mot de passe oublié ?", key="forgot_btn"):
            st.session_state.page = "reset_password"
            st.rerun()
    with col2:
        if st.button("Demander un accès", key="signup_btn"):
            st.session_state.page = "signup"
            st.rerun()

    st.markdown("""
        <div class="brand-footer">
            Plateforme de valorisation d'entreprise • © 2023
        </div>
    </div>
    """, unsafe_allow_html=True)






def page_reset_password():
    st.title("Réinitialiser le mot de passe")

    # Étape 1: Vérification email
    if st.session_state.reset_step is None:
        email = st.text_input("Entrez votre adresse email", value=st.session_state.reset_email, key="reset_email_input")

        if st.button("Vérifier", key="reset_check_btn"):
            if email:
                try:
                    conn = create_connection()
                    if conn:
                        cursor = conn.cursor()
                        cursor.execute("SELECT email FROM user WHERE email = %s", (email,))
                        if cursor.fetchone():
                            st.session_state.reset_email = email
                            st.session_state.reset_step = "set_new_password"
                            st.rerun()
                        else:
                            st.error("Aucun compte trouvé avec cette adresse email.")
                except Exception as e:
                    st.error(f"Erreur de vérification: {e}")
                finally:
                    if conn and conn.is_connected():
                        cursor.close()
                        conn.close()
            else:
                st.warning("Veuillez entrer un email")

    # Étape 2: Nouveau mot de passe
    elif st.session_state.reset_step == "set_new_password":
        st.success(f"Adresse vérifiée: {st.session_state.reset_email}")
        new_pw = st.text_input("Nouveau mot de passe", type="password", key="new_pw_input")
        confirm_pw = st.text_input("Confirmer le mot de passe", type="password", key="confirm_pw_input")

        if st.button("Enregistrer", key="reset_save_btn"):
            if new_pw and confirm_pw:
                if new_pw == confirm_pw:
                    try:
                        conn = create_connection()
                        if conn:
                            cursor = conn.cursor()
                            cursor.execute(
                                "UPDATE user SET password = %s WHERE email = %s",
                                (new_pw, st.session_state.reset_email)
                            )
                            conn.commit()
                            st.success("Mot de passe réinitialisé avec succès!")
                            # Réinitialisation des variables de session
                            st.session_state.reset_email = ""
                            st.session_state.reset_step = None

                    except Exception as e:
                        st.error(f"Erreur de mise à jour: {e}")
                    finally:
                        if conn and conn.is_connected():
                            cursor.close()
                            conn.close()
                else:
                    st.error("Les mots de passe ne correspondent pas")
            else:
                st.warning("Veuillez remplir tous les champs")

    if st.button("Retour à la connexion", key="reset_back_btn"):
        st.session_state.reset_email = ""
        st.session_state.reset_step = None
        st.session_state.page = "login"
        st.rerun()


# Routing principal
if st.session_state.page == "login":
    page_login()
elif st.session_state.page == "signup":
    page_signup()
elif st.session_state.page == "admin":
    page_admin()
elif st.session_state.page == "user":
    page_user()
elif st.session_state.page == "reset_password":
    page_reset_password()



