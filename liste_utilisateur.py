import streamlit as st
import mysql.connector
from mysql.connector import Error
import pandas as pd

# Configuration de la base de données
DB_CONFIG = {
    'host': 'localhost',
    'database': 'user',  # Nom de ta base de données
    'user': 'root',
    'password': '',
    'auth_plugin': 'mysql_native_password'
}

def create_connection():
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='',
            database='user',
            auth_plugin='mysql_native_password'
        )
        return conn
    except mysql.connector.Error as e:
        st.error(f"❌ Erreur de connexion MySQL : {e}")
        return None


def get_users():
    conn = create_connection()
    if conn:
        try:
            query = "SELECT * FROM user;"
            df = pd.read_sql(query, conn)
            st.write("✅ Requête exécutée, nombre de lignes :", len(df))
            return df
        except Exception as e:
            st.error(f"❌ Erreur lors de la récupération des données : {e}")
        finally:
            conn.close()
    else:
        st.error("❌ Connexion à la base échouée.")
    return pd.DataFrame()

def supprimer_utilisateur(email):
    conn = create_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM user WHERE email = %s", (email,))
            conn.commit()
        except Exception as e:
            st.error(f"❌ Erreur lors de la suppression : {e}")
        finally:
            conn.close()

def afficher_utilisateurs():
    st.title("👥 Liste des utilisateurs")

    df_users = get_users()

    if df_users.empty:
        st.warning("⚠️ Aucune donnée à afficher.")
        return

    st.success(f"✅ {len(df_users)} utilisateur(s) au total")

    # 🔍 Barre de recherche en haut
    recherche = st.text_input("🔍 Rechercher un utilisateur par email")

    if recherche:
        recherche = recherche.lower()
        masque = df_users['email'].str.lower().str.contains(recherche)
        df_filtré = df_users[masque]

        if not df_filtré.empty:
            st.subheader("🔎 Résultats de la recherche")
            for idx, row in df_filtré.iterrows():
                col1, col2 = st.columns([6, 1])
                col1.write(row['email'])
                if col2.button("🗑️ Supprimer", key=f"del_{row['email']}"):
                    supprimer_utilisateur(row['email'])
                    st.success(f"L'utilisateur {row['email']} a été supprimé.")
                    st.experimental_rerun()
        else:
            st.warning("Aucun utilisateur ne correspond à votre recherche.")
    else:
        st.subheader("📋 Tous les utilisateurs")
        for idx, row in df_users.iterrows():
            col1, col2 = st.columns([6, 1])
            col1.write(row['email'])
            if col2.button("🗑️ Supprimer", key=f"del_{row['email']}"):
                supprimer_utilisateur(row['email'])
                st.success(f"L'utilisateur {row['email']} a été supprimé.")
                st.rerun()
