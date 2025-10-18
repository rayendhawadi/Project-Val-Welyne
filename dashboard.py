import streamlit as st
import pandas as pd
import plotly.express as px
import matplotlib.pyplot as plt
import seaborn as sns
def explorer_data(fichier):
    df=pd.read_csv(fichier)
    L=["Genre","Age","Situation familiale","Marié","Nombre d'enfants","Revenu annuel","Montant moyen des achats"
       ,"Fréquence d’achat","Spending Score","Temps moyen en boutique","Taux de retour","Carte bancaire"
       ,"Membre fidélité","Points fidélité","Utilise appli mobile","Activité réseaux sociaux"]
    for col in L:
        if col not in df.columns:
            raise ValueError("il y a une colonne manquante")
    return(df)

def hist_plot(df):
    st.subheader("📊 Distribution des variables numériques")
    colonnes = [
        "Age", "Revenu annuel", "Montant moyen des achats", "Fréquence d’achat",
        "Spending Score", "Temps moyen en boutique", "Taux de retour", "Points fidélité"
    ]
    for col in colonnes:
        fig = plt.figure(figsize=(8, 4))
        sns.histplot(df[col], kde=True, bins=20, color="skyblue")
        plt.title(f"Distribution de {col}")
        st.pyplot(fig)

def box_plot(df):
    st.subheader("📦 Analyse Boxplot")
    variables_categorique = ["Marié", "Genre"]
    variables_numeriques = [
        "Montant moyen des achats", "Fréquence d’achat", "Spending Score",
        "Points fidélité", "Taux de retour"
    ]
    for cat in variables_categorique:
        for num in variables_numeriques:
            fig = plt.figure(figsize=(8, 4))
            sns.boxplot(x=cat, y=num, data=df, palette="Set2")
            plt.title(f"{num} en fonction de {cat}")
            st.pyplot(fig)


def corr(data):
    st.subheader("Corroleation of data")
    data_num=data.select_dtypes(include=["int64","float"])
    fig=plt.figure(figsize=(8,4))
    sns.heatmap(data_num.corr(),annot=True,cmap="YlGnBu")
    st.pyplot(fig)


def pie_plot(data):
    colonnes = ["Utilise appli mobile", "Carte bancaire", "Situation familiale", "Membre fidélité"]

    fig, axs = plt.subplots(2, 2, figsize=(12, 10))  # 2x2 layout
    axs = axs.flatten()  # pour itérer facilement

    for i, col in enumerate(colonnes):
        counts = data[col].value_counts()
        axs[i].pie(counts, labels=counts.index, autopct='%1.1f%%', startangle=90)
        axs[i].set_title(f"{col}")

    # Supprimer les axes vides s'il y en a (utile si <4 colonnes)
    for j in range(i + 1, len(axs)):
        axs[j].axis("off")

    plt.tight_layout()
    st.pyplot(fig)

def scatter(data):
    st.subheader("📍 Graphique de dispersion interactif")

    colonnes_numeriques = data.select_dtypes(include=["int64", "float", "float64"]).columns

    if len(colonnes_numeriques) < 2:
        st.warning("Pas assez de variables numériques pour un scatter plot.")
        return

    col1 = st.selectbox("🟦 Axe horizontal (X)", colonnes_numeriques, key="scatter_x")
    col2 = st.selectbox("🟥 Axe vertical (Y)", colonnes_numeriques, key="scatter_y")

    fig = plt.figure(figsize=(8, 6))
    sns.scatterplot(data=data, x=col1, y=col2, color="blue", alpha=0.6)
    plt.title(f"{col2} en fonction de {col1}")
    plt.xlabel(col1)
    plt.ylabel(col2)

    st.pyplot(fig)
    plt.close(fig)

def bar_plot(data):
    st.subheader("📊 Barplot : moyenne des valeurs numériques par catégorie")

    # Listes des variables disponibles
    L = ["Genre", "Situation familiale", "Marié", "Membre fidélité"]
    M = ["Montant moyen des achats", "Spending Score", "Points fidélité"]

    # Choix interactifs
    col1 = st.selectbox("🗂️ Choisir la variable catégorielle :", L, key="axe_x")
    col2 = st.selectbox("🔢 Choisir la variable numérique :", M, key="axe_y")

    # Vérification des colonnes
    if col1 in data.columns and col2 in data.columns:
        # Agrégation : moyenne par catégorie
        grouped_data = data.groupby(col1)[col2].mean().reset_index().sort_values(by=col2, ascending=False)

        # Création du graphique
        fig = plt.figure(figsize=(8, 5))
        sns.barplot(data=grouped_data, x=col1, y=col2, palette="Set2")  # barplot horizontal
        plt.title(f"Moyenne de '{col2}' par '{col1}'")
        plt.xlabel(col1)
        plt.ylabel(col2)

        st.pyplot(fig)
        plt.close(fig)

    else:
        st.warning("Une ou plusieurs colonnes sélectionnées ne sont pas valides.")

def pivot_heatmap(df):
    cat_columns = df.select_dtypes(include=["object", "category"]).columns
    num_columns = df.select_dtypes(include=["int64", "float64"]).columns

    if len(cat_columns) < 2 or len(num_columns) == 0:
        st.warning("Pas assez de colonnes valides pour cette visualisation.")
        return
    st.subheader("🔥 Heatmap croisée entre catégories")
    cat1 = st.selectbox("Catégorie en ligne", df.select_dtypes(include="object").columns, key="pivot1")
    cat2 = st.selectbox("Catégorie en colonne", df.select_dtypes(include="object").columns, key="pivot2")
    val = st.selectbox("Valeur numérique à agréger", df.select_dtypes(include=["int64", "float"]).columns)

    table = df.pivot_table(index=cat1, columns=cat2, values=val, aggfunc='mean')
    fig = plt.figure(figsize=(10, 6))
    sns.heatmap(table, annot=True, cmap="YlOrBr")
    plt.title(f"{val} moyen entre {cat1} et {cat2}")
    st.pyplot(fig)
    plt.close(fig)


import streamlit as st
import seaborn as sns
import matplotlib.pyplot as plt
import plotly.express as px


def visualisation_personnalisee(df):
    st.subheader("📌 Visualisation personnalisée")

    colonnes = df.columns.tolist()
    colonnes_numeriques = df.select_dtypes(include=["int64", "float64"]).columns.tolist()
    colonnes_categorique = df.select_dtypes(include=["object", "category"]).columns.tolist()

    type_graph = st.selectbox("📊 Choisir le type de graphique :", [
        "Histogramme", "Courbe (évolution dans le temps)", "Scatter Plot", "Boxplot", "Barplot"
    ])

    if type_graph == "Histogramme":
        colonne = st.selectbox("Choisir la colonne numérique :", colonnes_numeriques)
        fig = plt.figure(figsize=(8, 4))
        sns.histplot(df[colonne], kde=True, bins=20, color="skyblue")
        plt.title(f"Distribution de {colonne}")
        st.pyplot(fig)

    elif type_graph == "Courbe (évolution dans le temps)":
        x_col = st.selectbox("⏱️ Axe des X (temps, ex: 'Annee') :", colonnes)
        y_col = st.selectbox("📈 Valeur à tracer :", colonnes_numeriques)
        fig = plt.figure(figsize=(8, 4))
        sns.lineplot(data=df, x=x_col, y=y_col, marker="o")
        plt.title(f"{y_col} au fil de {x_col}")
        st.pyplot(fig)

    elif type_graph == "Scatter Plot":
        x_col = st.selectbox("🟦 Axe X :", colonnes_numeriques, key="x_scatter")
        y_col = st.selectbox("🟥 Axe Y :", colonnes_numeriques, key="y_scatter")
        color = st.selectbox("🎨 Coder la couleur par (optionnel) :", [None] + colonnes)
        fig = px.scatter(df, x=x_col, y=y_col, color=color, title=f"{y_col} vs {x_col}")
        st.plotly_chart(fig)

    elif type_graph == "Boxplot":
        x_col = st.selectbox("🗂️ Variable catégorielle :", colonnes_categorique)
        y_col = st.selectbox("📏 Variable numérique :", colonnes_numeriques)
        fig = plt.figure(figsize=(8, 4))
        sns.boxplot(data=df, x=x_col, y=y_col, palette="Set2")
        plt.title(f"{y_col} par {x_col}")
        st.pyplot(fig)

    elif type_graph == "Barplot":
        x_col = st.selectbox("📊 Axe des catégories :", colonnes_categorique)
        y_col = st.selectbox("🔢 Valeur numérique (moyenne) :", colonnes_numeriques)
        grouped = df.groupby(x_col)[y_col].mean().reset_index().sort_values(by=y_col, ascending=False)
        fig = plt.figure(figsize=(10, 5))
        sns.barplot(data=grouped, x=x_col, y=y_col, palette="viridis")
        plt.xticks(rotation=45)
        plt.title(f"Moyenne de {y_col} par {x_col}")
        st.pyplot(fig)
from matplotlib.backends.backend_pdf import PdfPages
from io import BytesIO

def generer_pdf(df):
    # Crée un buffer mémoire
    buffer = BytesIO()

    # Ouvre un PDF temporaire
    with PdfPages(buffer) as pdf:
        # Ajoute chaque figure dans le PDF
        colonnes = [
            "Age", "Revenu annuel", "Montant moyen des achats", "Fréquence d’achat",
            "Spending Score", "Temps moyen en boutique", "Taux de retour", "Points fidélité"
        ]
        for col in colonnes:
            fig = plt.figure(figsize=(8, 4))
            sns.histplot(df[col], kde=True, bins=20, color="skyblue")
            plt.title(f"Distribution de {col}")
            pdf.savefig(fig)
            plt.close(fig)

        # Boxplots
        variables_categorique = ["Marié", "Genre"]
        variables_numeriques = [
            "Montant moyen des achats", "Fréquence d’achat", "Spending Score",
            "Points fidélité", "Taux de retour"
        ]
        for cat in variables_categorique:
            for num in variables_numeriques:
                fig = plt.figure(figsize=(8, 4))
                sns.boxplot(x=cat, y=num, data=df, palette="Set2")
                plt.title(f"{num} en fonction de {cat}")
                pdf.savefig(fig)
                plt.close(fig)

        # Heatmap de corrélation
        fig = plt.figure(figsize=(8, 4))
        sns.heatmap(df.select_dtypes(include=["int64", "float"]).corr(), annot=True, cmap="YlGnBu")
        plt.title("Matrice de corrélation")
        pdf.savefig(fig)
        plt.close(fig)

        # Pie charts
        colonnes_pie = ["Utilise appli mobile", "Carte bancaire", "Situation familiale", "Membre fidélité"]
        fig, axs = plt.subplots(2, 2, figsize=(12, 10))
        axs = axs.flatten()
        for i, col in enumerate(colonnes_pie):
            counts = df[col].value_counts()
            axs[i].pie(counts, labels=counts.index, autopct='%1.1f%%', startangle=90)
            axs[i].set_title(f"{col}")
        for j in range(i + 1, len(axs)):
            axs[j].axis("off")
        plt.tight_layout()
        pdf.savefig(fig)
        plt.close(fig)

    # Revenir au début du buffer
    buffer.seek(0)
    return buffer


# 👉 Ajoute ce code dans ton application Streamlit
if "df" in locals() or "df" in globals():
    if st.button("📄 Générer et Télécharger le PDF des Graphiques"):
        pdf_buffer = generer_pdf(df)
        st.download_button(
            label="⬇️ Télécharger le PDF",
            data=pdf_buffer,
            file_name="visualisations.pdf",
            mime="application/pdf"
        )