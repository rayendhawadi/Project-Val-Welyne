import pandas as pd
import os
import random
import smtplib
from email.message import EmailMessage

DB_PATH = "userdb.csv"

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_EMAIL = "ton_email@gmail.com"        # ← Mets ici ton email d’envoi
SMTP_PASSWORD = "ton_mdp_app"               # ← Mets ici ton mot de passe application

def send_code_email(dest_email, code):
    msg = EmailMessage()
    msg['Subject'] = "Votre code de validation Welyne"
    msg['From'] = SMTP_EMAIL
    msg['To'] = dest_email
    msg.set_content(f"Votre code de validation est : {code}")

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as smtp:
            smtp.starttls()
            smtp.login(SMTP_EMAIL, SMTP_PASSWORD)
            smtp.send_message(msg)
        return True
    except Exception as e:
        print("Erreur envoi mail:", e)  # <-- Affiche l'erreur complète dans ta console
        return False


def load_users():
    if not os.path.exists(DB_PATH):
        return pd.DataFrame(columns=["email", "password"])
    return pd.read_csv(DB_PATH)

def generate_code():
    return str(random.randint(100000, 999999))
