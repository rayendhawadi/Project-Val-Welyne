import pandas as pd
import numpy as np
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from sklearn.linear_model import LinearRegression
from catboost import CatBoostRegressor
from lightgbm import LGBMRegressor
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, AdaBoostRegressor
from xgboost import XGBRegressor
from sklearn.neighbors import KNeighborsRegressor
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import io
from sklearn.model_selection import GridSearchCV

def lire_donnees_csv(fichier):
    df = pd.read_csv(fichier)

    colonnes_requises = [
        'Annee',
        'Revenus',
        'Charges', 'Croissance_revenus', 'Nombre_employes', 'Fondateurs_exp', 'Levees_de_fonds', 'Stade',
        'Taille_marche'
        , 'Résultat_net', 'P/B', 'ROE', 'ROA', 'Marge_net', 'Taux_endettement'
        , 'EBITDA', 'Concurrents', 'Croissance_du_secteur', 'P/E'
        , 'Flux_de_tresorerie', 'Tresorerie', 'Capitalisation_boursiere', 'Secteur', 'Pays'
        , 'Capitaux_propres', 'Total_actifs', 'Dette_totale'
    ]

    for col in colonnes_requises:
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
    for col in df_clean.select_dtypes(include=['float64', 'int64']).columns:
        df_clean[col].fillna(df_clean[col].median(), inplace=True)
    for col in df_clean.select_dtypes(include=['object']).columns:
        df_clean[col].fillna("Inconnu", inplace=True)
    return df_clean


def preprocess(df, reference_columns=None):
    colonnes_cat = ['Secteur', 'Pays']
    colonnes_num = [col for col in df.columns if col not in colonnes_cat + ['Capitalisation_boursiere']]

    df_encoded = pd.get_dummies(df, columns=colonnes_cat, drop_first=True)

    if reference_columns:
        for col in reference_columns:
            if col not in df_encoded.columns:
                df_encoded[col] = 0
        df_encoded = df_encoded[reference_columns]

    return df_encoded


def get_model(modele_choisi, optimiser=False, X_train=None, y_train=None):
    if not optimiser:
        modeles = {
            'Régression Linéaire': LinearRegression(),
            'Arbre de Décision': DecisionTreeRegressor(max_depth=5),
            'Forêt Aléatoire': RandomForestRegressor(n_estimators=100, max_depth=5),
            'XGBoost': XGBRegressor(),
            'KNN': KNeighborsRegressor(),
            'Gradient Boosting': GradientBoostingRegressor(),
            'AdaBoost': AdaBoostRegressor(),
            'LightGBM': LGBMRegressor(random_state=42),
            'CatBoost': CatBoostRegressor(verbose=0, random_state=42)
        }
        return modeles.get(modele_choisi, RandomForestRegressor())

    else:
        if modele_choisi == 'LightGBM':
            param_grid = {
                'num_leaves': [31, 50, 70],
                'learning_rate': [0.05, 0.1, 0.2],
                'n_estimators': [100, 200, 300],
                'max_depth': [-1, 10, 20]
            }
            base_model = LGBMRegressor(random_state=42)
            grid = GridSearchCV(base_model, param_grid, cv=3, scoring='r2', n_jobs=1, verbose=1)
            grid.fit(X_train, y_train)
            return grid.best_estimator_

        elif modele_choisi == 'CatBoost':
            param_grid = {
                'iterations': [200, 500],
                'learning_rate': [0.03, 0.1],
                'depth': [6, 8, 10],
            }
            base_model = CatBoostRegressor(verbose=0, random_state=42)
            grid = GridSearchCV(base_model, param_grid, cv=3, scoring='r2', n_jobs=1, verbose=1)
            grid.fit(X_train, y_train)
            return grid.best_estimator_

        else:
            return get_model(modele_choisi, optimiser=False)




def faire_prediction(model, scaler, df_exemple, colonnes_reference):
    df_processed = preprocess(df_exemple, colonnes_reference)
    X_scaled = scaler.transform(df_processed)
    return model.predict(X_scaled)[0]


def gener_pdf1(nom_modele, metriques, input_features, prediction):
    """Génère un PDF avec les résultats de la prédiction"""

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)

    styles = getSampleStyleSheet()
    elements = []

    # Titre
    elements.append(Paragraph("Rapport de Prédiction - Capitalisation Boursière", styles['Title']))
    elements.append(Spacer(1, 12))

    # Section Modèle
    elements.append(Paragraph("Détails du Modèle", styles['Heading2']))
    elements.append(Paragraph(f"Modèle utilisé: {nom_modele}", styles['Normal']))
    elements.append(Spacer(1, 12))

    # Métriques
    elements.append(Paragraph("Performances du Modèle", styles['Heading2']))
    data_metriques = [
        ["Métrique", "Valeur"],
        ["R² Score", f"{metriques['r2']:.3f}"],
        ["RMSE", f"{metriques['rmse']:.2f}"],
        ["MAE", f"{metriques['mae']:.2f}"]
    ]
    table_metriques = Table(data_metriques)
    table_metriques.setStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ])
    elements.append(table_metriques)
    elements.append(Spacer(1, 12))

    # Features d'entrée
    elements.append(Paragraph("Caractéristiques de la Startup", styles['Heading2']))
    data_features = [["Caractéristique", "Valeur"]]
    for key, value in input_features.items():
        if isinstance(value, float):
            data_features.append([key, f"{value:.2f}"])
        else:
            data_features.append([key, str(value)])

    table_features = Table(data_features)
    table_features.setStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ])
    elements.append(table_features)
    elements.append(Spacer(1, 12))

    # Résultat de la prédiction
    elements.append(Paragraph("Résultat de la Prédiction", styles['Heading2']))
    elements.append(Paragraph(f"Capitalisation boursière prédite: {prediction:,.2f} M$", styles['Normal']))

    # Construction du PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer