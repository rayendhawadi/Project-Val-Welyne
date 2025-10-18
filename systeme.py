import pandas as pd
import streamlit as st

def read_csv_systeme(fichier):
    df = pd.read_csv(fichier)
    L = ["user_id", "product_id", "rating", "timestamp", "interaction_type", "price", "quantity", "session_id", "device", "location"]
    for col in L:
        if col not in df.columns:
            raise ValueError(f"Colonne manquante dans le fichier CSV : {col}")
    return df


def explorer_donnees(df):
    st.subheader("📏 Dimensions du dataset")
    st.write(f"Nombre de lignes : {df.shape[0]}")
    st.write(f"Nombre de colonnes : {df.shape[1]}")
    st.subheader("📊 Statistiques descriptives")
    st.write(df.describe())

def get_nbr_null(df):
    return df.isnull().sum().sum()

def clean_data(df):
    df_clean = df.copy()
    # Exemple simple : remplir les valeurs numériques manquantes par la moyenne
    for col in df_clean.select_dtypes(include=['float64', 'int64']).columns:
        df_clean[col].fillna(df_clean[col].mean(), inplace=True)

    # Pour les colonnes catégorielles, on peut remplacer par 'Inconnu'
    for col in df_clean.select_dtypes(include=['object']).columns:
        df_clean[col].fillna("Inconnu", inplace=True)

    return df_clean

from sklearn.preprocessing import OneHotEncoder
import pandas as pd

def preprocess(df):
    # Séparer les colonnes numériques et catégorielles
    colonnes_cat = df.select_dtypes(include='object').columns.tolist()
    colonnes_num = df.select_dtypes(exclude='object').columns.tolist()

    # One-hot encoding avec pandas.get_dummies
    df_cat_encoded = pd.get_dummies(df[colonnes_cat], drop_first=True)

    # Fusionner avec les colonnes numériques
    df_num = df[colonnes_num].copy()
    df_final = pd.concat([df_num, df_cat_encoded], axis=1)

    return df_final

def label_clusters(cluster_summary):
    labels = {}
    for cluster_id, row in cluster_summary.iterrows():
        # Exemple d’attribution simple, adapte selon tes variables clés
        if row['Spending Score (1-100)'] > 70 and row['Fréquence d’achat (par mois)'] > 10:
            labels[cluster_id] = "Client Fidèle"
        elif row['Revenu annuel (k$)'] > 70:
            labels[cluster_id] = "Client Premium"
        elif row['Spending Score (1-100)'] < 40 and row['Fréquence d’achat (par mois)'] < 3:
            labels[cluster_id] = "Client À Risque"
        else:
            labels[cluster_id] = "Client Standard"
    return labels