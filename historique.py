import streamlit as st
import pandas as pd
import numpy as np
import seaborn as sns
import os
CSV_PATH = "historique.csv"
def charger_historique():
    if os.path.exists(CSV_PATH):
        return pd.read_csv(CSV_PATH)
    else:
        return pd.DataFrame(columns=[
            "id", "date", "entreprise", "type_analyse", "resultat", "score", "details"
        ])

# 🗑️ Supprimer une ligne par ID
def supprimer_ligne(historique_df, id_suppr):
    historique_df = historique_df[historique_df["id"] != id_suppr]
    historique_df.to_csv(CSV_PATH, index=False)
    return historique_df