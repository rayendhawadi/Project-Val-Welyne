import sklearn
from sklearn.cluster import DBSCAN
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.metrics import silhouette_score
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.preprocessing import LabelEncoder
import plotly.express as px
from mpl_toolkits.mplot3d import Axes3D
from fpdf import FPDF
import base64
from io import BytesIO

def read_csv_cust(fichier):
     df=pd.read_csv(fichier)
     L=["Revenu annuel (k$)","Montant moyen des achats (k$)","Fréquence d’achat (par mois)"
     ,"Spending Score (1-100)"
        ]
     for col in L :
         if col  not in df.columns:
           raise ValueError(f"Colonne manquante dans le fichier CSV : {col}")
     return(df)

def explorer_donnes_cus(df):
     st.subheader("📏 Dimensions du dataset")
     st.write(f"Nombre de lignes : {df.shape[0]}")
     st.write(f"Nombre de colonnes : {df.shape[1]}")
     st.subheader("📊 Statistiques descriptives")
     st.write(df.describe())


def get_is_null(df):
    return(df.isnull().sum().sum())

def clean_cust(df):
    df_copy=df.copy()
    for col in df.select_dtypes(include=["int64","float"]).columns:
        df_copy[col]=df_copy[col].fillna(df_copy[col].mean())
    for col in df.select_dtypes(include="object").columns:
        df_copy[col]=df_copy[col].fillna(df_copy[col].mode()[0])
    return  df_copy

def encoder_colonnes_cat(df):
    df_encoded = df.copy()
    cat_cols = df_encoded.select_dtypes(include='object').columns
    for col in cat_cols:
        le = LabelEncoder()
        df_encoded[col] = le.fit_transform(df_encoded[col])
    return df_encoded


def preprocess_pca(df, n_components=2):
    scaler = StandardScaler()
    df_scaled = scaler.fit_transform(df)
    pca = PCA(n_components=n_components)
    df_pca = pca.fit_transform(df_scaled)
    return df_pca

def kmeans_cluster(df_pca, n_clusters=4):
    model = KMeans(n_clusters=n_clusters, random_state=42)
    labels = model.fit_predict(df_pca)
    score = silhouette_score(df_pca, labels)
    return labels, model.cluster_centers_, score


def plot_clusters_2d(df,n_clusters, col1, col2,y_kmeans):
    if col1 not in df.columns or col2 not in df.columns :
        raise ValueError("Une ou plusieurs colonnes spécifiées n'existent pas dans le DataFrame.")
    if (n_clusters == 4):
        fig = plt.figure(figsize=(15, 10), facecolor='none')  # <-- Ajout de facecolor='none'

        # Désactiver le fond du cadre de la figure
        fig.patch.set_alpha(0.0)

        # Configurer le fond du plot comme transparent
        ax = plt.gca()
        ax.set_facecolor('none')
        plt.scatter(df.loc[y_kmeans == 0, col1], df.loc[y_kmeans == 0, col2],  c="red",
                   label="cluster 0")
        plt.scatter(df.loc[y_kmeans == 1, col1], df.loc[y_kmeans == 1, col2],  c="blue",
                   label="cluster 1")
        plt.scatter(df.loc[y_kmeans == 2, col1], df.loc[y_kmeans == 2, col2],  c="yellow",
                   label="cluster 2")
        plt.scatter(df.loc[y_kmeans == 3, col1], df.loc[y_kmeans == 3, col2], c="black",
                   label="cluster 3")

        plt.xlabel(col1)
        plt.ylabel(col2)
        plt.title("Visualisation 2D des clusters")
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)
    elif (n_clusters == 3):
        fig = plt.figure(figsize=(15,10))
        plt.scatter(df.loc[y_kmeans == 0, col1], df.loc[y_kmeans == 0, col2], c="red",label="cluster 0")
        plt.scatter(df.loc[y_kmeans == 1, col1], df.loc[y_kmeans == 1, col2], c="blue",label="cluster 1")
        plt.scatter(df.loc[y_kmeans == 2, col1], df.loc[y_kmeans == 2, col2],  c="yellow",label="cluster 2")

        plt.xlabel(col1)
        plt.ylabel(col2)
        plt.title("Visualisation 2D des clusters")
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)
    elif (n_clusters == 5):
        fig = plt.figure(figsize=(15,10))
        plt.scatter(df.loc[y_kmeans == 0, col1], df.loc[y_kmeans == 0, col2], c="red",
                   label="cluster 0")
        plt.scatter(df.loc[y_kmeans == 1, col1], df.loc[y_kmeans == 1, col2], c="blue",
                   label="Cluster 1")
        plt.scatter(df.loc[y_kmeans == 2, col1], df.loc[y_kmeans == 2, col2], c="yellow",
                   label="cluster 2")
        plt.scatter(df.loc[y_kmeans == 3, col1], df.loc[y_kmeans == 3, col2], c="black",
                   label="cluster 3")
        plt.scatter(df.loc[y_kmeans == 4, col1], df.loc[y_kmeans == 4, col2], c="pink",
                   label="cluster 4")
        plt.xlabel(col1)
        plt.ylabel(col2)
        plt.title("Visualisation 2D des clusters")
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)

    elif (n_clusters == 2):
        fig = plt.figure(figsize=(15,10))
        plt.scatter(df.loc[y_kmeans == 0, col1], df.loc[y_kmeans == 0, col2], c="red",label="cluster 0")
        plt.scatter(df.loc[y_kmeans == 1, col1], df.loc[y_kmeans == 1, col2], c="blue",label="cluster 1")
        plt.xlabel(col1)
        plt.ylabel(col2)
        plt.title("Visualisation 2D des clusters")
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig, transparent=True)

def plot_clusters_3d(df,n_clusters, col1, col2, col3,y_kmeans):
    if col1 not in df.columns or col2 not in df.columns or col3 not in df.columns:
        raise ValueError("Une ou plusieurs colonnes spécifiées n'existent pas dans le DataFrame.")
    if(n_clusters==4):
        fig = plt.figure(figsize=(7, 7), facecolor='none')
        fig.patch.set_alpha(0.0)  # Fond de la figure transparent

        ax = fig.add_subplot(111, projection='3d')
        ax.set_facecolor('none')  # Fond du graphique transparent

        # Configurer les axes pour qu'ils soient transparents
        ax.xaxis.set_pane_color((0.0, 0.0, 0.0, 0.0))
        ax.yaxis.set_pane_color((0.0, 0.0, 0.0, 0.0))
        ax.zaxis.set_pane_color((0.0, 0.0, 0.0, 0.0))
        ax = fig.add_subplot(111, projection='3d')
        ax.scatter(df.loc[y_kmeans==0,col1],df.loc[y_kmeans==0,col2],df.loc[y_kmeans==0,col3],c="red",label="cluster 0")
        ax.scatter(df.loc[y_kmeans == 1, col1], df.loc[y_kmeans == 1, col2], df.loc[y_kmeans == 1, col3], c="blue", label="cluster 1")
        ax.scatter(df.loc[y_kmeans == 2, col1], df.loc[y_kmeans == 2, col2], df.loc[y_kmeans == 2, col3], c="yellow",label="cluster 2")
        ax.scatter(df.loc[y_kmeans == 3, col1], df.loc[y_kmeans == 3, col2], df.loc[y_kmeans == 3, col3], c="black", label="cluster 3")
        ax.set_xlabel(col1)
        ax.set_ylabel(col2)
        ax.set_zlabel(col3)
        ax.set_title("Visualisation 3D des clusters")
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)
    elif(n_clusters==3):
        fig = plt.figure(figsize=(7, 7))
        ax = fig.add_subplot(111, projection='3d')
        ax.scatter(df.loc[y_kmeans == 0, col1], df.loc[y_kmeans == 0, col2], df.loc[y_kmeans == 0, col3], c="red",
                   label="cluster 0")
        ax.scatter(df.loc[y_kmeans == 1, col1], df.loc[y_kmeans == 1, col2], df.loc[y_kmeans == 1, col3], c="blue",
                   label="cluster 1")
        ax.scatter(df.loc[y_kmeans == 2, col1], df.loc[y_kmeans == 2, col2], df.loc[y_kmeans == 2, col3], c="yellow",
                   label="cluster 2")
        ax.set_xlabel(col1)
        ax.set_ylabel(col2)
        ax.set_zlabel(col3)
        ax.set_title("Visualisation 3D des clusters")
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)
    elif (n_clusters == 5):
        fig = plt.figure(figsize=(7, 7))
        ax = fig.add_subplot(111, projection='3d')
        ax.scatter(df.loc[y_kmeans == 0, col1], df.loc[y_kmeans == 0, col2], df.loc[y_kmeans == 0, col3], c="red",
                   label="cluster 0")
        ax.scatter(df.loc[y_kmeans == 1, col1], df.loc[y_kmeans == 1, col2], df.loc[y_kmeans == 1, col3], c="blue",
                   label="cluster 1")
        ax.scatter(df.loc[y_kmeans == 2, col1], df.loc[y_kmeans == 2, col2], df.loc[y_kmeans == 2, col3], c="yellow",
                   label="cluster 2")
        ax.scatter(df.loc[y_kmeans == 3, col1], df.loc[y_kmeans == 3, col2], df.loc[y_kmeans == 3, col3], c="black",
                   label="cluster 3")
        ax.scatter(df.loc[y_kmeans == 4, col1], df.loc[y_kmeans == 4, col2], df.loc[y_kmeans == 4, col3], c="pink",
                   label="cluster 4")
        ax.set_xlabel(col1)
        ax.set_ylabel(col2)
        ax.set_zlabel(col3)
        ax.set_title("Visualisation 3D des clusters")
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)
    elif (n_clusters == 2):
        fig = plt.figure(figsize=(7, 7))
        ax = fig.add_subplot(111, projection='3d')
        ax.scatter(df.loc[y_kmeans == 0, col1], df.loc[y_kmeans == 0, col2], df.loc[y_kmeans == 0, col3], c="red",
                   label="cluster 0")
        ax.scatter(df.loc[y_kmeans == 1, col1], df.loc[y_kmeans == 1, col2], df.loc[y_kmeans == 1, col3], c="blue",
                   label="cluster 1")
        ax.set_xlabel(col1)
        ax.set_ylabel(col2)
        ax.set_zlabel(col3)
        ax.set_title("Visualisation 3D des clusters")
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig, transparent=True)

import tempfile
import os

def generate_pdf(fig2d, fig3d, k_best, silhouette_score_value):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    pdf.cell(200, 10, txt="Rapport de Clustering Client", ln=True, align='C')
    pdf.ln(10)
    pdf.cell(200, 10, txt=f"Nombre optimal de clusters : {k_best}", ln=True)
    pdf.cell(200, 10, txt=f"Silhouette Score : {silhouette_score_value:.3f}", ln=True)
    pdf.ln(10)

    # Créer des fichiers temporaires pour les figures
    with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp2d:
        fig2d.savefig(tmp2d.name)
        pdf.image(tmp2d.name, x=10, y=None, w=180)

    with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp3d:
        fig3d.savefig(tmp3d.name)
        pdf.add_page()
        pdf.image(tmp3d.name, x=10, y=None, w=180)

    # Nettoyage des fichiers temporaires
    os.remove(tmp2d.name)
    os.remove(tmp3d.name)

    return pdf.output(dest='S').encode('latin1')


