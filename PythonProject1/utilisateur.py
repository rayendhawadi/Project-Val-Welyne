import yfinance as yf
import streamlit as st
import matplotlib.pyplot as plt
from fpdf import FPDF
from fpdf import FPDF
import numpy as np
import pandas as pd
import requests
from datetime import datetime
import json
from sklearn.cluster import DBSCAN
import os
import DateTime
from io import BytesIO
from fpdf import FPDF  # s'assurer que l'import existe aussi ici
from petite_entreprise import *
from dash import *
import datetime
from petite_entreprise import *
from prediction import *
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO
from datetime import datetime
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor ,BaggingRegressor,StackingRegressor,GradientBoostingRegressor,AdaBoostRegressor,VotingRegressor
from sklearn.metrics import r2_score,mean_squared_error,mean_absolute_error
from customer import *
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from dashboard import generer_pdf
from PIL import Image
from fpdf import FPDF
from petite_entreprise import *
import plotly.express as px
from mpl_toolkits.mplot3d import Axes3D
from dashboard import explorer_data,hist_plot,box_plot,pie_plot,corr,scatter,bar_plot,pivot_heatmap,visualisation_personnalisee
from systeme import label_clusters,preprocess,explorer_donnees
def dcf_valuation(cash_flows, discount_rate=0.1, terminal_growth=0.02, periods=5):
    npv = 0
    for t in range(1, periods + 1):
        npv += cash_flows[t - 1] / ((1 + discount_rate) ** t)  # actualisation des cash flows annuels
    terminal_value = cash_flows[-1] * (1 + terminal_growth) / (discount_rate - terminal_growth)  # valeur terminale
    npv += terminal_value / ((1 + discount_rate) ** periods)  # actualisation de la valeur terminale
    return npv


def create_valuation_pdf(nom, secteur, stade, methodes, results):
    pdf = FPDF()
    pdf.add_page()

    # Configurer pour supporter les caractères spéciaux
    pdf.set_doc_option('core_fonts_encoding', 'utf-8')

    # En-tête
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, 'Rapport de Valorisation', 0, 1, 'C')
    pdf.ln(10)

    # Informations de base - remplacer € par EUR si nécessaire
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 10, f'Entreprise: {nom}', 0, 1)
    pdf.cell(0, 10, f'Secteur: {secteur} | Stade: {stade}', 0, 1)
    pdf.ln(10)

    # Méthodes utilisées
    pdf.set_font('Arial', 'B', 14)
    pdf.cell(0, 10, 'Methodes utilisees:', 0, 1)  # Sans accents pour éviter les problèmes
    pdf.set_font('Arial', '', 12)

    for methode, used in methodes.items():
        if used:
            pdf.cell(0, 10, f'- {methode.replace("€", "EUR")}', 0, 1)
    pdf.ln(10)

    # Résultats - remplacer € par EUR
    pdf.set_font('Arial', 'B', 14)
    pdf.cell(0, 10, 'Resultats:', 0, 1)
    pdf.set_font('Arial', '', 12)

    for key, value in results.items():
        display_value = f"{value:,.2f} EUR" if isinstance(value, float) else str(value).replace("€", "EUR")
        pdf.cell(0, 10, f'{key}: {display_value}', 0, 1)

    pdf.ln(10)

    # Date
    pdf.cell(0, 10, f'Genere le: {datetime.datetime.now().strftime("%d/%m/%Y %H:%M")}', 0, 1)

    return pdf
def afficher_courbe_pe(ticker):
    stock = yf.Ticker(ticker)
    try:
        eps_ttm = stock.info.get("trailingEps", None)
        if eps_ttm is None or eps_ttm == 0:
            st.warning(f"EPS non disponible pour calculer le P/E pour {ticker}.")
            return
        hist = stock.history(period="1y", interval="1mo")
        hist.dropna(inplace=True)
        hist["P/E"] = hist["Close"] / eps_ttm
        fig, ax = plt.subplots()
        ax.plot(hist.index, hist["P/E"], marker='o', linestyle='-', color='blue')
        ax.set_title(f"Évolution du P/E sur 12 mois ({ticker})")
        ax.set_ylabel("P/E Ratio")
        ax.set_xlabel("Date")
        ax.grid(True)
        st.pyplot(fig)
    except Exception as e:
        st.error(f"Erreur lors de la génération du graphique P/E pour {ticker}: {e}")

def afficher_courbe_ps(ticker):
    stock = yf.Ticker(ticker)
    try:
        sales_per_share = stock.info.get("revenuePerShare", None)
        if sales_per_share is None or sales_per_share == 0:
            st.warning(f"Chiffre d'affaires par action (Revenue per Share) non disponible pour calculer le P/S pour {ticker}.")
            return

        hist = stock.history(period="1y", interval="1mo")
        hist.dropna(inplace=True)
        hist["P/S"] = hist["Close"] / sales_per_share

        fig, ax = plt.subplots()
        ax.plot(hist.index, hist["P/S"], marker='o', linestyle='-', color='blue')
        ax.set_title(f"📊 Évolution du P/S sur 12 mois ({ticker})")
        ax.set_ylabel("P/S Ratio")
        ax.set_xlabel("Date")
        ax.grid(True)
        st.pyplot(fig)

    except Exception as e:
        st.error(f"❌ Erreur lors de la génération du graphique P/S pour {ticker} : {e}")

def afficher_courbe_pb(ticker):
    stock = yf.Ticker(ticker)
    try:
        book_value = stock.info.get("bookValue", None)
        if book_value is None or book_value == 0:
            st.warning(f"Valeur comptable (Book Value) non disponible pour calculer le P/B pour {ticker}.")
            return
        hist = stock.history(period="1y", interval="1mo")
        hist.dropna(inplace=True)
        hist["P/B"] = hist["Close"] / book_value
        fig, ax = plt.subplots()
        ax.plot(hist.index, hist["P/B"], marker='o', linestyle='-', color='green')
        ax.set_title(f"Évolution du P/B sur 12 mois ({ticker})")
        ax.set_ylabel("P/B Ratio")
        ax.set_xlabel("Date")
        ax.grid(True)
        st.pyplot(fig)
    except Exception as e:
        st.error(f"Erreur lors de la génération du graphique P/B pour {ticker}: {e}")


def calculate_revenue_cagr(ticker, years=3):
    try:
        stock = yf.Ticker(ticker)
        financials = stock.financials

        if 'Total Revenue' in financials.index and len(financials.columns) >= years + 1:
            revenues = financials.loc['Total Revenue'].sort_index(ascending=True)

            if len(revenues) >= years + 1:
                end_revenue = revenues.iloc[-1]
                start_revenue = revenues.iloc[-(years + 1)]

                if start_revenue > 0:
                    cagr = ((end_revenue / start_revenue) ** (1 / years)) - 1
                    return cagr
        return None
    except Exception as e:
        return None


def calculate_fcf(ticker):
    try:
        stock = yf.Ticker(ticker)
        cashflow_statement = stock.cashflow_statements

        if cashflow_statement.empty:
            return None

        latest_cashflow = cashflow_statement.iloc[:, 0]

        operating_cash_flow = latest_cashflow.get('Total Cash From Operating Activities', None)
        capital_expenditures = latest_cashflow.get('Capital Expenditures', None)

        if operating_cash_flow is not None and capital_expenditures is not None:
            fcf = operating_cash_flow + capital_expenditures
            return fcf
        return None
    except Exception as e:
        return None


def get_sector_averages(ticker):
    """Récupère les moyennes sectorielles pour P/E, P/B, Marge Nette, Croissance du Chiffre d'Affaires, P/S, P/FCF"""
    sector_data = {
        'Technology': {'pe': 25.3, 'pb': 6.2, 'net_margin': 18.5, 'avg_revenue_billions': 100, 'revenue_cagr_3yr': 0.15,
                       'ps': 5.0, 'pfcf': 30.0},
        'Financial Services': {'pe': 12.1, 'pb': 1.8, 'net_margin': 15.2, 'avg_revenue_billions': 50,
                               'revenue_cagr_3yr': 0.05, 'ps': 2.0, 'pfcf': 15.0},
        'Healthcare': {'pe': 22.4, 'pb': 4.3, 'net_margin': 12.7, 'avg_revenue_billions': 75, 'revenue_cagr_3yr': 0.10,
                       'ps': 3.5, 'pfcf': 25.0},
        'Consumer Cyclical': {'pe': 18.7, 'pb': 3.5, 'net_margin': 8.9, 'avg_revenue_billions': 40,
                              'revenue_cagr_3yr': 0.08, 'ps': 1.5, 'pfcf': 20.0},
        'Communication Services': {'pe': 16.2, 'pb': 2.9, 'net_margin': 14.3, 'avg_revenue_billions': 60,
                                   'revenue_cagr_3yr': 0.12, 'ps': 3.0, 'pfcf': 22.0}
    }

    try:
        stock = yf.Ticker(ticker)
        sector = stock.info.get('sector', '')
        return sector_data.get(sector, {'pe': None, 'pb': None, 'net_margin': None, 'avg_revenue_billions': None,
                                        'revenue_cagr_3yr': None, 'ps': None, 'pfcf': None}).copy()
    except:
        return {'pe': None, 'pb': None, 'net_margin': None, 'avg_revenue_billions': None, 'revenue_cagr_3yr': None,
                'ps': None, 'pfcf': None}

def afficher_graphe_valorisation(dcf_value, comparables_value, ev_value, ticker):
    st.subheader("📊 Comparaison des Méthodes de Valorisation")

    # Méthodes restantes
    methods = ["💸 DCF", "🧮 Comparables", "🏢 EV"]
    values = [dcf_value, comparables_value, ev_value]

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(methods, values, color=['#1abc9c', '#9b59b6', '#e67e22'])

    ax.set_ylabel("Valorisation estimée ($)")
    ax.set_title(f"Valeurs estimées par méthode de valorisation - {ticker}")
    ax.grid(True, axis='y', linestyle='--', alpha=0.5)

    for bar in bars:
        yval = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, yval + (yval * 0.01), f"${yval:,.0f}", ha='center', fontsize=10)

    st.pyplot(fig)

def calculer_eps(ticker_symbol):
    ticker = yf.Ticker(ticker_symbol)
    info = ticker.info

    # Données récupérées
    net_income = info.get('netIncomeToCommon', None)  # Bénéfice net pour actions ordinaires
    pref_dividends = info.get('preferredStockDividends', 0)  # Dividendes actions préférentielles (peut être None)
    shares_outstanding = info.get('sharesOutstanding', None)  # Nombre d’actions ordinaires en circulation

    if net_income is None or shares_outstanding is None:
        print("Données insuffisantes pour calculer l'EPS.")
        return None

    if pref_dividends is None:
        pref_dividends = 0

    # Calcul de l'EPS
    eps = (net_income - pref_dividends) / shares_outstanding

    return eps

def display_metric(title, value, suffix="", color="default"):
    """Affichage stylisé d'une métrique"""
    if value is None:
        st.error(f"{title} : Données non disponibles")
    else:
        st.markdown(f"""
            <div style="padding: 12px; border-radius: 10px; background-color: {'#F0F2F6' if color=='default' else color}; margin-bottom: 10px;">
                <strong>{title} :</strong> <span style="font-size: 1.2em;">{value}{suffix}</span>
            </div>
        """, unsafe_allow_html=True)


def evaluate_top_percentile(company_ticker, all_company_data, metric_name, higher_is_better=True,
                            percentile_target=0.20):



    valid_companies = []
    for ticker, data in all_company_data.items():
        if metric_name in data and data[metric_name] is not None and not pd.isna(data[metric_name]):
            valid_companies.append({'ticker': ticker, 'value': data[metric_name]})

    if not valid_companies:
        return False, f"Pas de données valides pour '{metric_name}' pour la comparaison."

    if len(valid_companies) < 2:  # Nécessite au moins deux points pour une comparaison significative
        return False, f"Pas assez de comparables avec des données valides pour '{metric_name}' pour faire une évaluation significative."
    if higher_is_better:
        sorted_companies = sorted(valid_companies, key=lambda x: x['value'], reverse=True)
    else:  # Lower is better
        sorted_companies = sorted(valid_companies, key=lambda x: x['value'])
    target_rank = -1
    for i, company in enumerate(sorted_companies):
        if company['ticker'] == company_ticker:
            target_rank = i + 1  # Rang commence à 1
            break
    if target_rank == -1:  # Si la cible n'est pas dans les données valides
        return False, f"La société cible n'a pas de données valides pour '{metric_name}'."
    total_companies = len(sorted_companies)
    current_percentile = (target_rank / total_companies)
    if current_percentile <= percentile_target:
        value_format = "{:.2f}"
        if metric_name in ["Marge Nette", "Croissance CA (3 ans)"]:
            value_format = "{:.2%}"  # Pourcentages

        target_value = all_company_data[company_ticker].get(metric_name)

        status = "félicitations" if higher_is_better else "très bien"
        if metric_name == "Croissance CA (3 ans)":
            return True, f"*{company_ticker}* ({value_format.format(target_value)}) est dans le *top {int(percentile_target * 100)}%* ({target_rank}/{total_companies}) pour la *{metric_name}* au sein de ce groupe de comparables."
        elif metric_name == "Marge Nette":
            return True, f"*{company_ticker}* ({value_format.format(target_value)}) a une *{metric_name}* dans le *top {int(percentile_target * 100)}%* ({target_rank}/{total_companies}) au sein de ce groupe de comparables."
        else:  # Ratios de valorisation
            return True, f"*{company_ticker}* ({value_format.format(target_value)}) a un *{metric_name}* dans le *top {int(percentile_target * 100)}%* ({target_rank}/{total_companies}) (valeurs plus faibles) au sein de ce groupe de comparables."

    else:
        return False, f"{company_ticker} n'est pas dans le top {int(percentile_target * 100)}% pour la {metric_name} ({target_rank}/{total_companies})."

def get_total_revenue(ticker_symbol):
    ticker = yf.Ticker(ticker_symbol)
    info = ticker.info

    # Total Revenue (TTM)
    total_revenue = info.get('totalRevenue', None)

    if total_revenue is None:
        print("Donnée chiffre d'affaires non disponible.")
        return None

    return total_revenue


def generate_valuation_pdf(nom, secteur, stade, results):
    pdf = FPDF()
    pdf.add_page()

    # Configuration pour supporter les caractères spéciaux
    pdf.set_font("Arial", size=12)

    # Fonction pour nettoyer le texte avant l'insertion
    def clean_text(text):
        return text.encode('latin1', 'replace').decode('latin1')

    # En-tête
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, clean_text("Rapport de Valorisation d'Entreprise"), 0, 1, 'C')
    pdf.ln(10)

    # Informations de base
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, clean_text("Informations Générales"), 0, 1)
    pdf.set_font("Arial", '', 12)
    pdf.cell(0, 10, clean_text(f"Entreprise: {nom}"), 0, 1)
    pdf.cell(0, 10, clean_text(f"Secteur: {secteur}"), 0, 1)
    pdf.cell(0, 10, clean_text(f"Stade: {stade}"), 0, 1)
    pdf.ln(15)

    # Section Résultats - Version texte sans emojis
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, clean_text("Résultats de la Valorisation"), 0, 1)
    pdf.ln(10)

    # Données financières
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(95, 10, clean_text("DCF (Actualisation Flux):"), 0, 0)
    pdf.set_font("Arial", '', 12)
    pdf.cell(95, 10, clean_text(f"{results['enterprise_value']:,.2f} EUR"), 0, 1)

    pdf.set_font("Arial", 'B', 12)
    pdf.cell(95, 10, clean_text("Discounted Revenue:"), 0, 0)
    pdf.set_font("Arial", '', 12)
    pdf.cell(95, 10, clean_text(f"{results['valeur_totale']:,.2f} EUR"), 0, 1)
    pdf.ln(5)

    pdf.set_font("Arial", 'B', 12)
    pdf.cell(95, 10, clean_text("Méthode des Multiples:"), 0, 0)
    pdf.set_font("Arial", '', 12)
    pdf.cell(95, 10, clean_text(f"{results['moy_valo']:,.2f} EUR"), 0, 1)

    pdf.set_font("Arial", 'B', 12)
    pdf.cell(95, 10, clean_text("Valeur ANR:"), 0, 0)
    pdf.set_font("Arial", '', 12)
    pdf.cell(95, 10, clean_text(f"{results['anr_value']:,.2f} EUR"), 0, 1)
    pdf.ln(5)

    pdf.set_font("Arial", 'B', 12)
    pdf.cell(95, 10, clean_text("Méthode Berkus:"), 0, 0)
    pdf.set_font("Arial", '', 12)
    pdf.cell(95, 10, clean_text(f"{results['valorisation_berkus']:,.2f} EUR"), 0, 1)

    pdf.set_font("Arial", 'B', 12)
    pdf.cell(95, 10, clean_text("Moyenne pondérée:"), 0, 0)
    pdf.set_font("Arial", '', 12)
    pdf.cell(95, 10, clean_text(f"{results['valorisation_ponderee']:,.2f} EUR"), 0, 1)
    pdf.ln(15)

    # Résultats d'ajustement
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, clean_text("Résultats d'ajustement"), 0, 1)
    pdf.set_font("Arial", '', 12)
    pdf.cell(0, 10, clean_text(f"Score pondéré: {results['score_pondere']:.2f}"), 0, 1)
    pdf.cell(0, 10, clean_text(f"Coefficient d'ajustement: {results['alpha'] * 100:.2f}%"), 0, 1)
    pdf.ln(5)

    # Valorisation finale
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, clean_text(f"Valorisation finale ajustée: {results['valo_finale']:,.2f} EUR"), 0, 1)
    pdf.ln(10)

    # Analyse CAPM
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, clean_text("Analyse CAPM"), 0, 1)
    pdf.set_font("Arial", '', 12)
    pdf.cell(0, 10, clean_text(f"Rendement attendu (CAPM): {results['R_attendu'] * 100:.2f}%"), 0, 1)
    pdf.cell(0, 10, clean_text(f"Alpha (surperformance): {results['alpha1'] * 100:.2f}%"), 0, 1)
    pdf.ln(10)

    # Valeur avec ajustement alpha si applicable
    if results['pond'] != "Pré-revenus":
        pdf.set_font("Arial", 'B', 12)  # 'B' pour gras, taille 12

        # Texte en gras avec la valeur ajustée
        pdf.cell(0, 10, f"Valeur avec ajustement alpha: {results['valeur_ajuste']:,.2f} EUR", 0, 1)

        # Ajouter un saut de ligne
        pdf.ln(10)

    # Interprétation (version texte sans emojis)
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, clean_text("Interprétation"), 0, 1)
    pdf.set_font("Arial", '', 12)
    if results['alpha1'] > 0.005:
        pdf.multi_cell(0, 10, clean_text("POSITIF - L'entreprise a surperformé le marché par rapport au risque pris."))
    elif results['alpha1'] < -0.005:
        pdf.multi_cell(0, 10, clean_text("ATTENTION - L'entreprise a sous-performé par rapport au rendement attendu."))
    else:
        pdf.multi_cell(0, 10, clean_text("NEUTRE - L'entreprise est proche du rendement attendu selon le modèle CAPM."))

    # Date et signature
    pdf.ln(15)
    pdf.cell(0, 10, clean_text(f"Date: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}"), 0, 1)
    pdf.cell(0, 10, clean_text("Signature:"), 0, 1)
    pdf.ln(20)

    return pdf


def page_user():
    # CSS pour le mode sombre de la sidebar
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"] {
            background-color: #111111 !important;
        }
        .sidebar .sidebar-content {
            background-color: #111111;
        }
        [data-testid="stSidebar"] .sidebar-selectbox label, 
        [data-testid="stSidebar"] .sidebar-radio label,
        [data-testid="stSidebar"] p, 
        [data-testid="stSidebar"] h1, 
        [data-testid="stSidebar"] h2, 
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] .markdown-text {
            color: white !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    # Votre menu sidebar
    menu = st.sidebar.radio("Navigation", [
        "Pricing et Décision", "Valoriser Grande Entreprise",
        "Valoriser Petite Entreprise", "Modéle ML",
        "Analyse des données", "Customer Segmentation"
    ])
    st.sidebar.markdown("### Menu utilisateur")

    st.markdown("""
        <style>
        /* Cibler les boutons dans la sidebar */
        section[data-testid="stSidebar"] button {
            background-color: transparent !important; /* Pas de fond */
            color: black !important;                 /* Texte noir */
            border: none !important;                 /* Pas de bordure */
            font-weight: bold;                       /* Texte plus visible */
            padding: 0.5rem 1rem;
            text-align: left;
        }
        </style>
    """, unsafe_allow_html=True)

    # Bouton "Se déconnecter"
    if st.sidebar.button("🚪 Se déconnecter"):
        st.session_state.page = "login"
    if menu == "Valoriser Grande Entreprise":
        logo = Image.open("Gemini_Generated_Image_axaz12axaz12axaz.jpg")
        st.image(logo, use_container_width=True)
        st.markdown("---")
        st.header("📈 Valorisation d'une grande entreprise")
        ticker = st.text_input("Entrez le ticker de la société (ex: AAPL, MSFT)")

        # Ajout d'un bouton pour afficher/masquer les seuils
        show_thresholds = st.checkbox("Définir des seuils personnalisés")
        st.markdown("""
        <div class="remarque-box">
            <p><strong>📌 Valorisation d'une grande entreprise</strong></p>
            <p><strong>Rôle de cette interface :</strong></p>
            <ul>
                <li>Valoriser une grande entreprise avec les méthodes DCF et les multiples de marché.</li>
                <li>Comparer avec des entreprises similaires du même secteur.</li>
                <li>Estimer la valeur théorique à partir des données financières clés.</li>
                <li>Générer un rapport PDF récapitulatif de la valorisation.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

        if show_thresholds:
            with st.expander("Paramètres des seuils"):
                st.subheader("Définir vos seuils personnalisés")
                seuil_price = st.number_input("Seuil minimum du prix de l'action ($)", min_value=0.0, value=0.0)
                seuil_shares = st.number_input("Seuil minimum du nombre d'actions en circulation", min_value=0, value=0)
                seuil_market_cap = st.number_input("Seuil minimum de la capitalisation boursière ($)", min_value=0.0,
                                                   value=0.0)
                seuil_pe = st.number_input("Seuil maximum du ratio P/E", min_value=0.0, value=50.0)
                seuil_pb = st.number_input("Seuil maximum du ratio P/B", min_value=0.0, value=10.0)
                seuil_roe = st.number_input("Seuil minimum du ROE (%)", min_value=0.0, value=10.0)
                seuil_ps = st.number_input("Seuil maximum du ratio P/S", min_value=0.0, value=5.0)
                seuil_pfcf = st.number_input("Seuil maximum du ratio P/FCF", min_value=0.0, value=30.0)
        else:
            seuil_price = seuil_shares = seuil_market_cap = 0
            seuil_pe = seuil_pb = seuil_roe = seuil_ps = seuil_pfcf = None

        if ticker:
            ticker = ticker.upper()
            try:
                stock = yf.Ticker(ticker)
                info = stock.info

                current_price = info.get('regularMarketPrice', None)
                market_cap = info.get('marketCap', None)
                eps = info.get('trailingEps', None)
                book_value = info.get('bookValue', None)
                total_debt = info.get('totalDebt', 0)
                cash = info.get('totalCash', 0)
                net_income = info.get('netIncomeToCommon', None)
                total_equity = info.get('totalStockholderEquity', None)
                shares_outstanding = info.get('sharesOutstanding', None)
                revenue = info.get('totalRevenue', None)
                ev = info.get('enterpriseValue', None)
                ebitda = info.get('ebitda', None)
                gross_profit = info.get("grossProfits", None)

                # Ratios
                pe_ratio = info.get('trailingPE', None) if eps else None
                pb_ratio = info.get('priceToBook', None) if book_value else None
                ps_ratio = info.get('priceToSalesTrailing12Months', None) if revenue else None

                st.title(f"📊 Données financières interactives pour {ticker.upper()}")

                col1, col2, col3 = st.columns(3)
                with col1:
                    display_metric("Cours actuel", f"${current_price:,.2f}" if current_price else None)
                    display_metric("P/E (Price to Earnings)", f"{pe_ratio:.2f}" if pe_ratio else None)
                    display_metric("P/B (Price to Book)", f"{pb_ratio:.2f}" if pb_ratio else None)
                with col2:
                    display_metric("P/S (Price to Sales)", f"{ps_ratio:.2f}" if ps_ratio else None)
                    display_metric("Valeur d’entreprise", f"${ev:,.2f}" if ev else None)
                    display_metric("EV/Chiffre d’affaires", f"{(ev / revenue):.2f}" if ev and revenue else None)
                with col3:
                    display_metric("EV/EBITDA", f"{(ev / ebitda):.2f}" if ev and ebitda else None)
                    display_metric("EPS (Bénéfice par action)", f"{eps:.4f}" if eps else None)
                    net_margin = (net_income / revenue * 100) if net_income and revenue else None
                    display_metric("Marge nette", f"{net_margin:.2f}%" if net_margin else None)

                st.subheader("📈 Revenus et Profits")
                display_metric("Chiffre d'affaires (Total Revenue)", f"${revenue:,.0f}" if revenue else None,
                               color="#E6F4EA")
                display_metric("Bénéfice brut (Gross Profit)", f"${gross_profit:,.2f}" if gross_profit else None,
                               color="#E6F0FA")
                display_metric("EBITDA", f"${ebitda:,.2f}" if ebitda else None, color="#F9EFEF")



                if show_thresholds:
                    st.subheader("🔔 Alerte sur les seuils")

                    if current_price < seuil_price:
                        st.warning(
                            f"⚠️ Le prix actuel ${current_price:.2f} est inférieur au seuil de ${seuil_price:.2f}.")
                    else:
                        st.success("✅ Le prix de l'action respecte le seuil défini.")

                    if shares_outstanding and shares_outstanding < seuil_shares:
                        st.warning(
                            f"⚠️ Nombre d'actions ({shares_outstanding:,}) inférieur au seuil ({seuil_shares:,})")
                    elif shares_outstanding:
                        st.success("✅ Nombre d'actions conforme.")

                    if market_cap < seuil_market_cap:
                        st.warning(
                            f"⚠️ Capitalisation boursière ${market_cap:,.2f} inférieure au seuil ${seuil_market_cap:,.2f}")
                    else:
                        st.success("✅ Capitalisation conforme.")

                    if pe_ratio and seuil_pe is not None and pe_ratio > seuil_pe:
                        st.warning(f"⚠️ P/E ratio ({pe_ratio:.2f}) au-dessus du seuil ({seuil_pe:.2f})")
                    elif pe_ratio:
                        st.success("✅ P/E ratio conforme.")

                    if pb_ratio and seuil_pb is not None and pb_ratio > seuil_pb:
                        st.warning(f"⚠️ P/B ratio ({pb_ratio:.2f}) au-dessus du seuil ({seuil_pb:.2f})")
                    elif pb_ratio:
                        st.success("✅ P/B ratio conforme.")



                st.subheader("Historique du prix de l'action sur 12 mois")
                hist = stock.history(period="1y")
                if hist.empty:
                    st.warning("Pas de données historiques disponibles.")
                else:
                    fig, ax = plt.subplots(figsize=(10, 4))
                    ax.plot(hist.index, hist['Close'], label="Prix de clôture")
                    ax.set_xlabel("Date")
                    ax.set_ylabel("Prix (USD)")
                    ax.legend()
                    st.pyplot(fig)

                    if shares_outstanding:
                        hist['MarketCap'] = hist['Close'] * shares_outstanding
                        st.subheader("Capitalisation boursière historique")
                        fig2, ax2 = plt.subplots(figsize=(10, 4))
                        ax2.plot(hist.index, hist['MarketCap'], label="Capitalisation", color='orange')
                        ax2.set_xlabel("Date")
                        ax2.set_ylabel("USD")
                        ax2.legend()
                        st.pyplot(fig2)

                with st.expander("📈 Visualisation P/E sur 12 mois"):
                    afficher_courbe_ps(ticker)

                with st.expander("📈 Visualisation P/B sur 12 mois"):
                    afficher_courbe_pb(ticker)
                with st.expander("📈 Visualisation P/S sur 12 mois"):
                        afficher_courbe_pb(ticker)

                st.markdown("---")
                st.subheader("🔍 Choisissez la méthode de valorisation")

                # Layout avec 3 boutons
                col1, col2= st.columns(2)

                if 'method' not in st.session_state:
                    st.session_state.method = None

                with col1:
                    if st.button("📜 Entreprise Value"):
                        st.session_state.method = "EV"

                with col2:
                    if st.button("📘 Comparaison"):
                        st.session_state.method = "Comparaison"



                # Affichage conditionnel selon la méthode sélectionnée
                method = st.session_state.method

                advice = ""
                dcf_value = None




                if method == "EV":

                    st.markdown("---")  # Séparateur visuel

                    st.header("📊 Vue d'ensemble de la Valeur d'Entreprise (EV)")
                    ev1 = info.get('enterpriseValue', None)
                    # Utilisation de st.metric pour une mise en avant visuelle du chiffre
                    st.metric(
                        label="Valeur d'Entreprise Actuelle",
                        value=f"{ev1:,.2f} $",  # Formatage en monnaie avec séparateur de milliers
                        # delta=delta_label, # Décommenter si vous avez une valeur de comparaison (delta)
                        # delta_color="normal" # "normal", "inverse", "off"
                    )

                elif method=="Comparaison":  # Comparaison
                    st.subheader("Comparaison avec les concurrents et la moyenne sectorielle")
                    comps_input = st.text_input("Entrez les tickers des comparables (séparés par des virgules):")

                    sector_averages = get_sector_averages(ticker)

                    if comps_input:
                        comps = [c.strip().upper() for c in comps_input.split(",") if c.strip()]

                        metrics_ratios = ["P/E", "P/B", "Marge Nette", "P/S", "P/FCF"]
                        metrics_revenue = ["Chiffre d'Affaires Annuel"]
                        metrics_growth = ["Croissance CA (3 ans)"]
                        all_metrics = metrics_ratios + metrics_revenue + metrics_growth

                        target_revenue_cagr = calculate_revenue_cagr(ticker)
                        target_data = {
                            "P/E": pe_ratio,
                            "P/B": pb_ratio,
                            "Marge Nette": net_margin,
                            "Chiffre d'Affaires Annuel": revenue,
                            "Croissance CA (3 ans)": target_revenue_cagr,
                            "P/S": ps_ratio,

                        }

                        sector_data_values = {
                            "P/E": sector_averages['pe'],
                            "P/B": sector_averages['pb'],
                            "Marge Nette": sector_averages['net_margin'],
                            "Chiffre d'Affaires Annuel": sector_averages['avg_revenue_billions'] * 1_000_000_000 if
                            sector_averages['avg_revenue_billions'] else None,
                            "Croissance CA (3 ans)": sector_averages['revenue_cagr_3yr'],
                            "P/S": sector_averages['ps'],
                            "P/FCF": sector_averages['pfcf']
                        }

                        comparable_data = {}
                        all_companies_for_percentile = {ticker: target_data}  # Inclure la cible

                        for comp in comps:
                            try:
                                c_stock = yf.Ticker(comp)
                                c_info = c_stock.info

                                c_price = c_info.get('regularMarketPrice')
                                c_eps = c_info.get('trailingEps')
                                c_book = c_info.get('bookValue')
                                c_net = c_info.get('netIncomeToCommon')
                                c_revenue = c_info.get('totalRevenue')
                                c_revenue_cagr = calculate_revenue_cagr(comp)
                                c_fcf = calculate_fcf(comp)

                                c_pe = c_price / c_eps if c_eps and c_eps != 0 and c_price else None
                                c_pb = c_price / c_book if c_book and c_book != 0 and c_price else None
                                c_net_margin = (
                                            c_net / c_revenue * 100) if c_net and c_revenue and c_revenue != 0 else None
                                c_ps = c_info.get('marketCap') / c_revenue if c_info.get(
                                    'marketCap') and c_revenue and c_revenue != 0 else None
                                c_pfcf = c_info.get('marketCap') / c_fcf if c_info.get(
                                    'marketCap') and c_fcf and c_fcf != 0 else None

                                comparable_data[comp] = {
                                    "P/E": c_pe,
                                    "P/B": c_pb,
                                    "Marge Nette": c_net_margin,
                                    "Chiffre d'Affaires Annuel": c_revenue,
                                    "Croissance CA (3 ans)": c_revenue_cagr,
                                    "P/S": c_ps,
                                    "P/FCF": c_pfcf
                                }
                                all_companies_for_percentile[comp] = comparable_data[
                                    comp]  # Ajouter aux données pour le percentile

                            except Exception as e:
                                st.error(f"Erreur lors de la récupération des données pour {comp}: {e}")
                                comparable_data[comp] = {m: None for m in all_metrics}
                                # Ne pas ajouter aux données pour le percentile si les données sont manquantes

                        # --- Affichage du tableau de comparaison ---
                        st.markdown("### Tableau de Comparaison des Métriques Clés")
                        comparison_df = pd.DataFrame(index=all_metrics)
                        comparison_df[ticker] = [target_data.get(m) for m in all_metrics]
                        comparison_df['Moyenne Sectorielle'] = [sector_data_values.get(m) for m in all_metrics]
                        for comp in comps:
                            comparison_df[comp] = [comparable_data[comp].get(m) for m in all_metrics]

                        def format_value(value, metric_name):
                            if value is None:
                                return "N/A"
                            if metric_name in ["Marge Nette", "Croissance CA (3 ans)"]:
                                return f"{value:.2%}"
                            elif metric_name == "Chiffre d'Affaires Annuel":
                                return f"${value / 1e9:,.2f}B"
                            else:
                                return f"{value:,.2f}"

                        st.dataframe(
                            comparison_df.apply(lambda col: [format_value(val, idx) for idx, val in col.items()],
                                                axis=0))

                        # --- Graphique de comparaison des Ratios (P/E, P/B, Marge Nette, P/S, P/FCF) ---
                        st.subheader("Comparaison des Ratios (P/E, P/B, Marge Nette, P/S, P/FCF)")
                        fig_ratios, ax_ratios = plt.subplots(figsize=(12, 6))

                        plot_ratios_data = pd.DataFrame(index=metrics_ratios)
                        plot_ratios_data[ticker] = [target_data.get(m) for m in metrics_ratios]
                        plot_ratios_data['Moyenne Sectorielle'] = [sector_data_values.get(m) for m in metrics_ratios]
                        for comp in comps:
                            plot_ratios_data[comp] = [comparable_data[comp].get(m) for m in metrics_ratios]

                        plot_ratios_data.plot(ax=ax_ratios, marker='o', linestyle='-', linewidth=2)

                        ax_ratios.set_title(f"Comparaison des Ratios: {ticker} vs Sectorielle vs Comparables")
                        ax_ratios.set_ylabel("Valeur des Ratios")
                        ax_ratios.set_xlabel("Ratio")
                        ax_ratios.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
                        ax_ratios.grid(True, linestyle='--', alpha=0.7)
                        plt.xticks(rotation=45, ha='right')
                        plt.tight_layout()
                        st.pyplot(fig_ratios)

                        st.markdown("#### Analyse des Ratios de Valorisation")
                        if ps_ratio is not None and sector_averages['ps'] is not None:
                            if ps_ratio > sector_averages['ps']:
                                st.warning(
                                    f"Le ratio P/S de {ticker} ({ps_ratio:.2f}) est supérieur à la moyenne sectorielle ({sector_averages['ps']:.2f}), suggérant une valorisation plus élevée par rapport aux ventes.")
                            else:
                                st.success(
                                    f"Le ratio P/S de {ticker} ({ps_ratio:.2f}) est inférieur ou égal à la moyenne sectorielle ({sector_averages['ps']:.2f}), potentiellement une valorisation plus attractive par rapport aux ventes.")


                        st.subheader("Comparaison du Chiffre d'Affaires Annuel (Dernier Exercice Fiscal)")
                        revenue_comps_plot_data = {}
                        if revenue is not None:
                            revenue_comps_plot_data[ticker] = revenue
                        if sector_data_values['Chiffre d\'Affaires Annuel'] is not None:
                            revenue_comps_plot_data['Moyenne Sectorielle'] = sector_data_values[
                                'Chiffre d\'Affaires Annuel']
                        for comp in comps:
                            if comparable_data[comp]['Chiffre d\'Affaires Annuel'] is not None:
                                revenue_comps_plot_data[comp] = comparable_data[comp]['Chiffre d\'Affaires Annuel']

                        if revenue_comps_plot_data:
                            revenue_df_plot = pd.DataFrame(list(revenue_comps_plot_data.items()),
                                                           columns=['Entité', 'Chiffre d\'Affaires'])
                            revenue_df_plot['Chiffre d\'Affaires (Milliards $)'] = revenue_df_plot[
                                                                                       'Chiffre d\'Affaires'] / 1_000_000_000

                            fig_rev, ax_rev = plt.subplots(figsize=(10, 6))
                            bars = ax_rev.bar(revenue_df_plot['Entité'],
                                              revenue_df_plot['Chiffre d\'Affaires (Milliards $)'], color='skyblue')
                            ax_rev.set_title("Chiffre d'Affaires Annuel (Dernier Exercice Fiscal)")
                            ax_rev.set_ylabel("Chiffre d'Affaires (Milliards $)")
                            ax_rev.ticklabel_format(style='plain', axis='y')
                            plt.xticks(rotation=45, ha='right')
                            plt.tight_layout()

                            for bar in bars:
                                yval = bar.get_height()
                                ax_rev.text(bar.get_x() + bar.get_width() / 2, yval + 0.5, f'{yval:,.1f}B', ha='center',
                                            va='bottom', fontsize=9)

                            st.pyplot(fig_rev)

                            if ticker in revenue_comps_plot_data and 'Moyenne Sectorielle' in revenue_comps_plot_data:
                                company_rev = revenue_comps_plot_data[ticker]
                                sector_rev = revenue_comps_plot_data['Moyenne Sectorielle']
                                if company_rev > sector_rev:
                                    st.success(
                                        f"Le chiffre d'affaires de {ticker} (${company_rev / 1e9:,.2f}B) est supérieur à la moyenne sectorielle (${sector_rev / 1e9:,.2f}B).")
                                elif company_rev < sector_rev:
                                    st.warning(
                                        f"Le chiffre d'affaires de {ticker} (${company_rev / 1e9:,.2f}B) est inférieur à la moyenne sectorielle (${sector_rev / 1e9:,.2f}B).")
                                else:
                                    st.info(
                                        f"Le chiffre d'affaires de {ticker} (${company_rev / 1e9:,.2f}B) est similaire à la moyenne sectorielle (${sector_rev / 1e9:,.2f}B).")
                        else:
                            st.warning("Aucune donnée de chiffre d'affaires disponible pour la comparaison.")



                        ev_ebitda_list = []
                        for comp in comps:
                            try:
                                c_stock = yf.Ticker(comp)
                                c_info = c_stock.info

                                c_market_cap = c_info.get("marketCap")
                                c_total_debt = c_info.get("totalDebt", 0)
                                c_cash = c_info.get("totalCash", 0)
                                c_ebitda = c_info.get("ebitda")

                                if not c_market_cap or not c_ebitda or c_ebitda == 0:
                                    st.warning(f"Données insuffisantes pour {comp} (MarketCap ou EBITDA manquant).")
                                    continue

                                c_ev = c_market_cap + c_total_debt - c_cash
                                ev_ebitda = c_ev / c_ebitda
                                ev_ebitda_list.append(ev_ebitda)

                            except Exception as e:
                                st.error(f"Erreur lors de la récupération des données pour {comp}: {e}")

                        if ev_ebitda_list:
                            median_ev_ebitda = np.median(ev_ebitda_list)
                            st.write(f"EV/EBITDA médian des comparables : {median_ev_ebitda:.2f}")

                            if ev and info.get("ebitda") and info["ebitda"] != 0:
                                company_ev_ebitda = ev / info["ebitda"]
                                st.write(f"EV/EBITDA de {ticker} : {company_ev_ebitda:.2f}")

                                estimated_value = median_ev_ebitda * info["ebitda"] - (total_debt - cash)
                                st.write(f"Valeur estimée selon la méthode comparables : ${estimated_value:,.2f}")

                                if estimated_value > market_cap:
                                    advice = "La société semble sous-évaluée par rapport aux comparables."
                                    st.success(advice)
                                else:
                                    advice = "La société semble surévaluée par rapport aux comparables."
                                    st.warning(advice)
                            else:
                                st.warning(
                                    "Données EV ou EBITDA manquantes pour la société cible, impossible d'estimer.")
                        else:
                            st.warning("Pas assez de données valides pour les comparables.")

                # Bouton de génération PDF stylisé (à mettre après tous les affichages conditionnels)
                st.markdown("---")
                st.subheader("📄 Générer un rapport PDF")

                if st.button("📥 Générer le rapport PDF (version stylisée)"):
                    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
                    from reportlab.lib import colors
                    from reportlab.lib.pagesizes import letter
                    from reportlab.lib.styles import getSampleStyleSheet
                    from io import BytesIO
                    from datetime import datetime

                    buffer = BytesIO()
                    doc = SimpleDocTemplate(buffer, pagesize=letter)
                    elements = []

                    styles = getSampleStyleSheet()
                    title = Paragraph(f"<b>Rapport de Valorisation : {ticker}</b>", styles["Title"])
                    date = Paragraph(f"Généré le {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles["Normal"])

                    elements.extend([title, date, Spacer(1, 20)])

                    # Données financières de base
                    data_fin = [
                        ["📊 Données financières", ""],
                        ["Cours actuel", f"${current_price:,.2f}"],
                        ["P/E", f"{pe_ratio:.2f}" if pe_ratio else "N/A"],
                        ["P/B", f"{pb_ratio:.2f}" if pb_ratio else "N/A"],
                        ["Market Cap", f"${market_cap:,.2f}" if market_cap else "N/A"],
                        ["EV", f"${ev:,.2f}" if ev else "N/A"],
                        ["EPS", f"{eps:.4f}" if eps else "N/A"],
                    ]

                    table = Table(data_fin, colWidths=[180, 250])
                    table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, -1), 10),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                        ('GRID', (0, 1), (-1, -1), 0.25, colors.grey),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ]))

                    elements.append(table)



                    # Méthode Comparaison
                    if method == "Comparaison" and sector_averages:
                        elements.append(Spacer(1, 20))
                        comp_title = Paragraph("📊 Méthode des Comparables", styles["Heading3"])
                        comp_desc = Paragraph(
                            "Analyse des ratios financiers par rapport aux moyennes sectorielles : P/S, Chiffre d'affaires, et estimation de valorisation.",
                            styles["Normal"]
                        )
                        elements.extend([comp_title, comp_desc, Spacer(1, 10)])

                        ps_row = []
                        if ps_ratio and sector_averages.get("ps"):
                            ps_analysis = "Sous-évalué" if ps_ratio < sector_averages["ps"] else "Surévalué"
                            ps_row = ["P/S", f"{ps_ratio:.2f} (Secteur: {sector_averages['ps']:.2f}) — {ps_analysis}"]

                        revenue_row = []
                        if revenue and sector_averages.get("avg_revenue_billions"):
                            rev_comp = revenue / 1e9
                            avg_rev = sector_averages["avg_revenue_billions"]
                            if rev_comp > avg_rev:
                                revenue_row = ["Chiffre d'affaires", f"${rev_comp:.2f}B > secteur ({avg_rev:.2f}B) ✅"]
                            elif rev_comp < avg_rev:
                                revenue_row = ["Chiffre d'affaires", f"${rev_comp:.2f}B < secteur ({avg_rev:.2f}B) ⚠️"]
                            else:
                                revenue_row = ["Chiffre d'affaires", f"${rev_comp:.2f}B = secteur ({avg_rev:.2f}B)"]

                        value_row = []
                        if estimated_value and market_cap:
                            compare = "✅ Sous-évalué" if estimated_value > market_cap else "⚠️ Surévalué"
                            value_row = ["Valeur estimée (EV/EBITDA)", f"${estimated_value:,.2f} — {compare}"]

                        # Assemble the table
                        comp_data = [row for row in [ps_row, revenue_row, value_row] if row]
                        if comp_data:
                            comp_table = Table(comp_data, colWidths=[180, 250])
                            comp_table.setStyle(TableStyle([
                                ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
                                ('FONTSIZE', (0, 0), (-1, -1), 10),
                            ]))
                            elements.append(comp_table)
                    # Méthode Valeur d'Entreprise (EV)
                    if method == "EV" and ev:
                        elements.append(Spacer(1, 20))
                        ev_title = Paragraph("🏢 Évaluation par la Valeur d'Entreprise (EV)", styles["Heading3"])
                        ev_desc = Paragraph(
                            "La valeur d'entreprise (EV) reflète la valorisation globale de l'entreprise, incluant sa dette et ses liquidités. "
                            "Elle est utile pour comparer des entreprises ayant des structures de capital différentes.",
                            styles["Normal"]
                        )

                        ev_table = Table([
                            ["Valeur d'entreprise actuelle (EV)", f"${ev:,.2f}"],
                        ], colWidths=[180, 250])
                        ev_table.setStyle(TableStyle([
                            ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
                            ('FONTSIZE', (0, 0), (-1, -1), 10),
                        ]))

                        elements.extend([ev_title, ev_desc, Spacer(1, 10), ev_table])

                    # Build the document
                    doc.build(elements)
                    buffer.seek(0)

                    # Téléchargement
                    st.download_button(
                        label="📄 Télécharger le rapport PDF stylisé",
                        data=buffer,
                        file_name=f"rapport_valorisation_{ticker}.pdf",
                        mime="application/pdf"
                    )

                with st.expander("ℹ️ Comprendre les méthodes de valorisation"):
                    st.markdown("""
                    ### 📕 1. Méthode DCF (Discounted Cash Flow)
                    Basée sur les <span style='color:#2F80ED'><strong>flux de trésorerie futurs estimés</strong></span>.

                    ✅ <span style='color:green'><strong>Avantage</strong></span> : Prend en compte les perspectives de croissance et la rentabilité future.  
                    ⚠️ <span style='color:orange'><strong>Sensibilité</strong></span> : Très sensible aux hypothèses (taux d'actualisation, croissance, prévisions).  
                    🧠 <span style='color:purple'><strong>Cas typique d’usage</strong></span> : Startups, entreprises en forte croissance.  
                    📌 *Si tu surestimes les flux futurs ou choisis un taux de croissance trop optimiste, la valeur DCF va exploser.*  
                    🔎 <span style='color:#999'><strong>Performance estimée :</strong></span> 75% - 85%

                    ---

                    ### 📘 2 . Comparaison avec d’autres entreprises
                    Analyse qualitative et quantitative basée sur le positionnement de l’entreprise face à ses concurrents, selon les multiples suivants :  
                    ➤ <code>P/E</code>, <code>P/B</code>, <code>P/S</code>

                    ✅ <span style='color:green'><strong>Avantage</strong></span> : Permet une vision contextuelle du marché et du secteur.  
                    ❗ <span style='color:red'><strong>Limite</strong></span> : Données parfois peu comparables, approche partiellement subjective.  
                    🧠 <span style='color:purple'><strong>Cas typique d’usage</strong></span> : Analyse concurrentielle ou étude de marché sectorielle.  
                    📌 *Nécessite un bon échantillon d’entreprises comparables.*  
                    🔎 <span style='color:#999'><strong>Performance estimée :</strong></span> 60% - 75%
                                        ---

                    ### 📙 3. Méthode EV (Enterprise Value)

                    Utilise la <span style='color:#2F80ED'><strong>valeur d’entreprise</strong></span> comme indicateur global de valorisation.  
                    Elle représente le coût théorique d’acquisition de l’entreprise, en incluant la dette et la trésorerie.

                    <br>
                    <div style='background-color:#f0f8ff; padding:10px; border-left: 4px solid #1e88e5; border-radius: 6px;'>
                        📐 <strong>Formule :</strong><br>
                        <code>EV = Capitalisation boursière + Dette - Trésorerie</code>
                    </div>

                    ✅ <span style='color:green'><strong>Avantage</strong></span> : Permet une comparaison juste entre entreprises ayant des structures financières différentes.  
                    ❗ <span style='color:red'><strong>Limite</strong></span> : Ne prend pas toujours en compte les actifs intangibles ni les synergies potentielles.  
                    🧠 <span style='color:purple'><strong>Cas typique d’usage</strong></span> : Analyse sectorielle, fusions-acquisitions, valorisation avancée.  
                    📌 *Utilisée avec des multiples comme EV/EBITDA, EV/Sales pour estimer la valorisation relative.*  
                    🔎 <span style='color:#999'><strong>Performance estimée :</strong></span> 70% - 85%

                    """, unsafe_allow_html=True)





            except Exception as e:
                st.error(f"Erreur lors de la récupération des données : {e}")



    elif menu == "Valoriser Petite Entreprise":
        logo = Image.open("Gemini_Generated_Image_axaz12axaz12axaz.jpg")
        st.image(logo, use_container_width=True)  # ou width=150 selon ta mise en page
        # main.py (Streamlit complet - site professionnel)
        st.set_page_config(layout="wide", page_title="Valorisation Startup Pro")

        with st.expander("🔍 Stratégie complète de valorisation utilisée"):
            st.markdown("""
            Nous utilisons **5 méthodes complémentaires** pour estimer la valeur d'une entreprise :

            1. **Discounted Cash Flow (DCF)** avec valeur terminale  
            2. **Discounted Revenue** avec valeur terminale  
            3. **Méthode des multiples** (EBITDA, résultat net, revenu)  
            4. **Méthode Actifs Nets Réévalués (ANR)**  
            5. **Méthode Berkus** (particulièrement pour les startups en pré-revenus)  

            Chaque méthode donne une estimation de la valeur. Pour combiner ces résultats, nous appliquons une **moyenne pondérée** en fonction du stade de développement de l’entreprise, avec les pondérations suivantes :

            | Stade                      | DCF  | Discounted Revenue | Multiples | ANR  | Berkus |
            |----------------------------|------|--------------------|-----------|------|--------|
            | Pré-revenus                | 0.00 | 0.00               | 0.08      | 0.08 | 0.84   |
            | Early stage                | 0.29 | 0.35               | 0.35      | 0.00 | 0.00   |
            | PME post-traction          | 0.49 | 0.19               | 0.30      | 0.12 | 0.00   |
            | Entreprise traditionnelle  | 0.25 | 0.13               | 0.25      | 0.47 | 0.00   |

            Après calcul de cette valorisation moyenne pondérée, nous intégrons un **ajustement qualitatif** basé sur des critères tels que la qualité du management, la propriété intellectuelle, la taille du marché, etc.

            Ce processus est le suivant :
            - Les critères qualitatifs sont notés par l’utilisateur sur une échelle de **1 à 5**.
            - Ces notes sont **normalisées** sur une échelle 0 à 1 :  
              note normalisée = (note - 1) / 4
            - Chaque critère a un **poids spécifique** selon le secteur d’activité et le stade de l’entreprise. Voici les poids dynamiques par secteur et stade :

            | Secteur \ Stade          | Pré-revenus                                      | Early stage                                     | PME post-traction                              | Entreprise traditionnelle                      |
            |-------------------------|-------------------------------------------------|------------------------------------------------|-----------------------------------------------|------------------------------------------------|
            | **Tech**                | [0.0926, 0.0926, 0.1389, 0.1667, 0.1111, 0.0926, 0.0741, 0.0648, 0.0741, 0.0926] | [0.1143, 0.1048, 0.1333, 0.1524, 0.0952, 0.1048, 0.0762, 0.0952, 0.0952, 0.0952] | [0.1304, 0.1043, 0.1043, 0.1043, 0.0696, 0.1043, 0.0870, 0.1043, 0.0957, 0.1043] | [0.1111, 0.0926, 0.0926, 0.0926, 0.0648, 0.1296, 0.1111, 0.1204, 0.1111, 0.1296] |
            | **Santé**               | [0.1176, 0.0980, 0.1373, 0.1569, 0.1471, 0.0882, 0.0882, 0.0784, 0.0686, 0.0882] | [0.1304, 0.1203, 0.1304, 0.1504, 0.1203, 0.1104, 0.0902, 0.1104, 0.0902, 0.1005] | [0.1351, 0.1064, 0.1160, 0.1064, 0.0960, 0.1159, 0.1064, 0.1255, 0.0960, 0.1064] | [0.1263, 0.1168, 0.0876, 0.0973, 0.0778, 0.1263, 0.1263, 0.1358, 0.1064, 0.1263] |
            | **Industrie**           | [0.0860, 0.0753, 0.1290, 0.1290, 0.1075, 0.1075, 0.1075, 0.0645, 0.0753, 0.1075] | [0.0980, 0.0882, 0.1176, 0.1078, 0.0882, 0.1176, 0.1078, 0.0882, 0.0882, 0.1078] | [0.1111, 0.1019, 0.1019, 0.0926, 0.0741, 0.1204, 0.1111, 0.1019, 0.0926, 0.1111] | [0.1204, 0.0964, 0.0803, 0.0645, 0.0565, 0.1204, 0.1204, 0.1045, 0.0964, 0.1204] |
            | **Services**            | [0.0918, 0.0816, 0.1327, 0.1429, 0.0918, 0.1122, 0.0714, 0.0816, 0.0816, 0.0918] | [0.1111, 0.1010, 0.1212, 0.1313, 0.0808, 0.1212, 0.0808, 0.1010, 0.1010, 0.1010] | [0.1327, 0.1122, 0.1122, 0.1122, 0.0714, 0.1327, 0.0918, 0.1224, 0.1122, 0.1122] | [0.1224, 0.0943, 0.0943, 0.0849, 0.0566, 0.1321, 0.1038, 0.1132, 0.1038, 0.1224] |

            - On calcule un **score pondéré** des notes normalisées :  
            - Le facteur d’ajustement est calculé avec un paramètre **beta** (par défaut 0.4) :  
              facteur ajustement=β×(score−0.5)\n
              avec une borne entre **-0.3** et **+0.3** pour éviter un impact trop important.

            - La valorisation finale ajustée devient :  
              Valeur finale=valeur moyenne ×(1+facteur ajustement)

            Cette méthode permet d’intégrer à la fois les données financières quantitatives et des éléments qualitatifs qui font la différence entre deux entreprises à même stade.

            ---

            **En résumé :**  
            - On calcule plusieurs valorisations par différentes méthodes.  
            - On fait une moyenne pondérée selon le stade de développement.  
            - On ajuste cette valeur avec un facteur qualitatif alpha.  
            - On obtient ainsi une valorisation finale équilibrée, fiable et personnalisée.
            """)
            st.expander("📈 Explication du facteur alpha (surperformance de l’entreprise)").markdown("""
            Le facteur **alpha** est une mesure utilisée en finance pour quantifier la **surperformance** d’une entreprise ou d’un actif financier par rapport à son rendement attendu.

            ### Données nécessaires :

            - **Taux sans risque (Rf)** : Le rendement d’un investissement sans risque, généralement une obligation d’État.  
            - **Bêta (β)** : Indicateur de la sensibilité du rendement de l’entreprise aux fluctuations du marché global.  
            - **Rendement du marché (Rm)** : Rendement moyen attendu du marché boursier ou du secteur.  
            - **Rendement réel de l’entreprise (Rréel)** : Rendement effectivement obtenu par l’entreprise.

            ### Formule de calcul :

            
            Le facteur alpha correspond à la différence entre le rendement réel et ce rendement attendu :  
            alpha=Rréel -(Rf+beta * (Rm-Rf))\n
            la valeur finale =la valeur moyenne pondérée *(1+alpha)\n
            Remarque : dans le stade pre-revenus on ne calcule pas le facteur alpha 
            ### Interprétation :

            - Un alpha positif signifie que l’entreprise a **surperformé** par rapport à ce que son risque (bêta) justifie.  
            - Un alpha négatif indique une **sous-performance**.  
            - Alpha est une mesure clé pour évaluer la valeur ajoutée réelle d’une entreprise ou d’un gestionnaire d’actifs.
            """)

        st.header("1. 🔢 Informations générales")
        nom = st.text_input("Nom de l'entreprise")
        import datetime
        annee_creation = st.number_input("Année de création", value=2020, min_value=1900,
                                         max_value=datetime.datetime.now().year)
        import datetime
        pays_list = [
            "Afghanistan", "Afrique du Sud", "Albanie", "Algérie", "Allemagne", "Andorre", "Angola",
            "Antigua-et-Barbuda",
            "Arabie Saoudite", "Argentine", "Arménie", "Australie", "Autriche", "Azerbaïdjan", "Bahamas", "Bahreïn",
            "Bangladesh", "Barbade", "Belgique", "Belize", "Bénin", "Bhoutan", "Biélorussie", "Birmanie", "Bolivie",
            "Bosnie-Herzégovine", "Botswana", "Brésil", "Brunei", "Bulgarie", "Burkina Faso", "Burundi", "Cambodge",
            "Cameroun", "Canada", "Cap-Vert", "Chili", "Chine", "Chypre", "Colombie", "Comores", "Congo",
            "République Démocratique du Congo", "Corée du Nord", "Corée du Sud", "Costa Rica", "Côte d’Ivoire",
            "Croatie",
            "Cuba", "Danemark", "Djibouti", "Dominique", "Égypte", "Émirats Arabes Unis", "Équateur", "Érythrée",
            "Espagne",
            "Estonie", "Eswatini", "États-Unis", "Éthiopie", "Fidji", "Finlande", "France", "Gabon", "Gambie",
            "Géorgie",
            "Ghana", "Grèce", "Grenade", "Guatemala", "Guinée", "Guinée-Bissau", "Guinée équatoriale", "Guyana",
            "Haïti",
            "Honduras", "Hongrie", "Inde", "Indonésie", "Irak", "Iran", "Irlande", "Islande", "Israël", "Italie",
            "Jamaïque",
            "Japon", "Jordanie", "Kazakhstan", "Kenya", "Kirghizistan", "Kiribati", "Koweït", "Laos", "Lesotho",
            "Lettonie",
            "Liban", "Libéria", "Libye", "Liechtenstein", "Lituanie", "Luxembourg", "Macédoine du Nord", "Madagascar",
            "Malaisie", "Malawi", "Maldives", "Mali", "Malte", "Maroc", "Marshall", "Maurice", "Mauritanie", "Mexique",
            "Micronésie", "Moldavie", "Monaco", "Mongolie", "Monténégro", "Mozambique", "Namibie", "Nauru", "Népal",
            "Nicaragua", "Niger", "Nigéria", "Norvège", "Nouvelle-Zélande", "Oman", "Ouganda", "Ouzbékistan",
            "Pakistan",
            "Palaos", "Palestine", "Panama", "Papouasie-Nouvelle-Guinée", "Paraguay", "Pays-Bas", "Pérou",
            "Philippines",
            "Pologne", "Portugal", "Qatar", "République Centrafricaine", "République Tchèque", "Roumanie",
            "Royaume-Uni",
            "Russie", "Rwanda", "Saint-Kitts-et-Nevis", "Sainte-Lucie", "Saint-Marin",
            "Saint-Vincent-et-les-Grenadines",
            "Salomon", "Salvador", "Samoa", "São Tomé-et-Principe", "Sénégal", "Serbie", "Seychelles", "Sierra Leone",
            "Singapour", "Slovaquie", "Slovénie", "Somalie", "Soudan", "Soudan du Sud", "Sri Lanka", "Suède", "Suisse",
            "Suriname", "Syrie", "Tadjikistan", "Tanzanie", "Tchad", "Thaïlande", "Timor oriental", "Togo", "Tonga",
            "Trinité-et-Tobago", "Tunisie", "Turkménistan", "Turquie", "Tuvalu", "Ukraine", "Uruguay", "Vanuatu",
            "Vatican", "Venezuela", "Viêt Nam", "Yémen", "Zambie", "Zimbabwe"
        ]
        pays = st.selectbox("🌍 Pays de l’entreprise", sorted(pays_list))


        nombre_employe = st.number_input("Nombre d'employés", value=0, min_value=0)

        st.header("2. 📊 Données financières (3 ans)")

        revenu, cogs, marge_brute, opex, da, ebitda, resultat_net, fcf = ([] for _ in range(8))

        for i in range(3):
            st.subheader(f"Année {i + 1}")

            rev = st.number_input(f"Chiffre d'affaires (€)", key=f"rev_{i}", min_value=0.0)







            eb = st.number_input(f"EBITDA (€)", key=f"ebitda_{i}", min_value=0.0)

            rn = st.number_input(f"Résultat net (optionnel) (€)", key=f"rn_{i}", min_value=0.0)
            cf = st.number_input(f"Free Cash Flow to Equity (FCF) (€)", key=f"fcf_{i}", min_value=0.0)

            revenu.append(rev)

            ebitda.append(eb)
            resultat_net.append(rn)
            fcf.append(cf)




        st.header(" 💰 Discounted Cash Flow (DCF)")

        # Saisie des flux de trésorerie futurs (années 4 à 7 par exemple)
        future_fcf = []
        for i in range(4, 8):
            fcf_fut = st.number_input(f"Free Cash Flow projeté année {i} (€)", key=f"future_fcf_{i}", min_value=0.0)
            future_fcf.append(fcf_fut)
        st.subheader("methode ANR")

        assets_reevalues = st.number_input("Total des actifs réévalués (€)", value=0.0, min_value=0.0,
                                           help="Valeur réelle marchande des actifs, après réévaluation")
        debts = st.number_input("Total des dettes (€)", value=0.0, min_value=0.0)
        equity = st.number_input("Capitaux propres (€)", value=0.0, min_value=0.0)


        st.subheader("methode de discount revenue ")
        projection_years = st.number_input("Durée de la projection (en années)", min_value=1, max_value=10, value=5)
        future_revenues = []
        for i in range(4, 4 + projection_years):
            rev_proj = st.number_input(f"Revenu projeté année {i} (€)", key=f"future_rev_{i}", min_value=0.0)
            future_revenues.append(rev_proj)

        st.subheader("Méthode des multiples 📊")
        multiple_ca = st.number_input("Multiple du chiffre d'affaires (Price/Sales) de l'année 3", min_value=0.0, value=2.0,
                                      step=0.1, format="%.2f")
        multiple_ebitda = st.number_input("Multiple de l'EBITDA (Price/EBITDA) de l'année 3", min_value=0.0, value=10.0, step=0.1,
                                          format="%.2f")
        multiple_resultat_net = st.number_input("Multiple du résultat net (Price/Earnings) de l'année 3", min_value=0.0, value=15.0,
                                                step=0.1, format="%.2f")

        with st.expander("ℹ️ Aide : Choix du multiple du chiffre d'affaires (Price / Sales)"):
            st.markdown("""
        | **Type d'Entreprise** | **Intervalle P/S Conseillé** | **Explications & Justifications** |
        |------------------------|-----------------------------|------------------------------------|
        | Entreprise mature (Industrie, Retail) | 0.5x – 3x | Faible croissance (<5%/an), marges serrées. Ex : Agroalimentaire, BTP |
        | PME/ETI rentables (Services, Tech) | 1x – 5x | Croissance modérée (5-15%), marges stables. Ex : Logiciels B2B |
        | Startups Tech / SaaS | 5x – 15x | Croissance >30%/an, revenus récurrents. Ex : SaaS avec faible churn |
        | Licornes / Scale-ups | 10x – 20x+ | Hyper-croissance (>50%/an), leadership. Ex : IA, Cloud |
        | Secteurs cycliques | 0.3x – 2x | Fortement dépendants du cycle économique. Ex : Immobilier, Énergie |
        """)

        with st.expander("ℹ️ Aide : Choix du multiple EBITDA (Price / EBITDA)"):
            st.markdown("""
        | **Secteur / Type d'Entreprise** | **Intervalle Typique** | **Justification** |
        |------------------------------|--------------------------|--------------------|
        | Industrie lourde & Manufacture | 4x – 8x | Faible croissance, coûts fixes élevés |
        | PME B2B (Consulting, Services) | 5x – 10x | EBITDA stable (15-25%), croissance modérée |
        | Tech (SaaS, Logiciels B2B) | 12x – 25x | Croissance rapide, marges élevées |
        | Commerce de détail | 3x – 7x | Marges faibles, forte concurrence |
        | Télécoms & Infrastructures | 6x – 12x | Actifs stables, prévisibilité du cash-flow |
        | Biotech / Pharma (dev) | 15x – 30x+ | Spéculatif, basé sur le potentiel R&D |
        | Hôtellerie / Restauration | 4x – 9x | Cyclique, dépend du tourisme |
        | Énergie (O&G, Renouvelables) | 3x – 8x | Volatilité liée aux commodités |
        """)

        with st.expander("ℹ️ Aide : Choix du multiple du résultat net (Price / Earnings - P/E)"):
            st.markdown("""
        | **Secteur / Type d'Entreprise** | **Intervalle Typique (P/E)** | **Explication** |
        |-----------------------------|----------------------------|------------------|
        | Grande Distribution (Retail) | 8x – 15x | Marges nettes faibles (2-4%), flux stables |
        | Services aux entreprises (Consulting) | 10x – 18x | Croissance modérée, dette faible |
        | Technologie (SaaS, Logiciels) | 20x – 45x | Forte croissance, scalabilité |
        | Biotech / Pharma | 15x – 30x | Valorisation spéculative sur pipeline R&D |
        | Énergie (O&G, Renouvelables) | 6x – 14x | Dépendance aux prix des matières premières |
        | Banques / Assurance | 6x – 12x | Secteur régulé, dépendant des taux |
        | Licornes non rentables | N/A | Résultat net négatif → utiliser P/S ou EV/EBITDA |
        """)
        st.title("Valorisation Startup - Méthode Berkus")

        # Valeurs maximales pour chaque critère (exemple en euros)
        max_idea = 60000000
        max_prototype = 6000000000
        max_team = 60000000000
        max_partnerships = 600000000000
        max_clients = 60000000000

        idea = st.number_input(f"Qualité de l'idée (max {max_idea:,} €)", min_value=0, max_value=max_idea, step=10000)
        prototype = st.number_input(f"Prototype ou produit minimum viable (max {max_prototype:,} €)", min_value=0,
                                    max_value=max_prototype, step=10000)
        team = st.number_input(f"Qualité de l'équipe (max {max_team:,} €)", min_value=0, max_value=max_team, step=10000)
        partnerships = st.number_input(f"Relations stratégiques ou partenariats (max {max_partnerships:,} €)",
                                       min_value=0, max_value=max_partnerships, step=10000)
        clients = st.number_input(f"Premiers clients ou tests de marché (max {max_clients:,} €)", min_value=0,
                                  max_value=max_clients, step=10000)

        # Calcul de la valorisation
        valorisation_berkus = idea + prototype + team + partnerships + clients

        st.header("3. 📈 Paramètres financiers & indicateurs")
        growth_rate = st.slider("Taux de croissance annuel du chiffre d’affaires (%)", 0.01, 1.0, 0.25)
        wacc = st.slider("Taux d'actualisation (WACC)", 0.05, 0.50, 0.25)
        exit_multiple = st.slider("Multiple de sortie (EBITDA)", 2.0, 10.0, 6.0)
        terminal_growth = st.slider("Croissance à long terme (%)", 0.01, 0.90, 0.03)


        st.header("4. 🧠 Questionnaire qualitatif (Score Alpha)")
        st.markdown("_Attribuez une note de 1 à 5 pour chaque critère :_")
        questions = [
            "Expérience de l'équipe", "Complémentarité des fondateurs", "Stade de développement du produit",
            "Niveau d'innovation", "Protection intellectuelle", "Taille du marché", "Barrières à l'entrée",
            "Traction commerciale", "Partenariats stratégiques", "Maturité globale de la startup"
        ]
        notes = [st.slider(q, 1, 5, 3, key=f"q_{i}") for i, q in enumerate(questions)]


        methodes = {
            "Méthode Berkus": True,
            "Méthode des multiples": True,
            "Discounted Cash Flow (DCF)": True,
            "Méthode Actifs Nets Réévalués (ANR)": True,
            "Discounted Revenue": True
        }

        secteur = st.selectbox(
            "📂 Secteur d'activité ",
            ["Tech", "Santé", "Industrie", "Services"]
        )
        stade = st.selectbox(
            "Choisissez le stade de développement de l'entreprise",
            [
                "Pré-revenus",
                "Early stage",
                "PME post-traction",
                "Entreprise traditionnelle"
            ]
        )
        poids_qualitatifs_dynamiques = {
            "Tech": {
                "Pré-revenus": [0.0926, 0.0926, 0.1389, 0.1667, 0.1111, 0.0926, 0.0741, 0.0648, 0.0741, 0.0926],
                "Early stage": [0.1143, 0.1048, 0.1333, 0.1524, 0.0952, 0.1048, 0.0762, 0.0952, 0.0952, 0.0952],
                "PME post-traction": [0.1304, 0.1043, 0.1043, 0.1043, 0.0696, 0.1043, 0.0870, 0.1043, 0.0957, 0.1043],
                "Entreprise traditionnelle": [0.1111, 0.0926, 0.0926, 0.0926, 0.0648, 0.1296, 0.1111, 0.1204, 0.1111, 0.1296]
            },
            "Santé": {
                "Pré-revenus": [0.1176, 0.0980, 0.1373, 0.1569, 0.1471, 0.0882, 0.0882, 0.0784, 0.0686, 0.0882],
                "Early stage": [0.1304, 0.1203, 0.1304, 0.1504, 0.1203, 0.1104, 0.0902, 0.1104, 0.0902, 0.1005],
                "PME post-traction": [0.1351, 0.1064, 0.1160, 0.1064, 0.0960, 0.1159, 0.1064, 0.1255, 0.0960, 0.1064],
                "Entreprise traditionnelle": [0.1263, 0.1168, 0.0876, 0.0973, 0.0778, 0.1263, 0.1263, 0.1358, 0.1064, 0.1263]
            },
            "Industrie": {
                "Pré-revenus": [0.0860, 0.0753, 0.1290, 0.1290, 0.1075, 0.1075, 0.1075, 0.0645, 0.0753, 0.1075],
                "Early stage": [0.0980, 0.0882, 0.1176, 0.1078, 0.0882, 0.1176, 0.1078, 0.0882, 0.0882, 0.1078],
                "PME post-traction": [0.1111, 0.1019, 0.1019, 0.0926, 0.0741, 0.1204, 0.1111, 0.1019, 0.0926, 0.1111],
                "Entreprise traditionnelle": [0.1204, 0.0964, 0.0803, 0.0645, 0.0565, 0.1204, 0.1204, 0.1045, 0.0964, 0.1204]
            },
            "Services": {
                "Pré-revenus": [0.0918, 0.0816, 0.1327, 0.1429, 0.0918, 0.1122, 0.0714, 0.0816, 0.0816, 0.0918],
                "Early stage": [0.1111, 0.1010, 0.1212, 0.1313, 0.0808, 0.1212, 0.0808, 0.1010, 0.1010, 0.1010],
                "PME post-traction": [0.1327, 0.1122, 0.1122, 0.1122, 0.0714, 0.1327, 0.0918, 0.1224, 0.1122, 0.1122],
                "Entreprise traditionnelle": [0.1224, 0.0943, 0.0943, 0.0849, 0.0566, 0.1321, 0.1038, 0.1132, 0.1038, 0.1224]
            }
        }
        st.title("📈 Calculateur  Surperformance d'une entreprise")



        # Entrée des données par l'utilisateur
        st.subheader("🧾 Entrez vos données financières")

        col1, col2 = st.columns(2)

        with col1:
            R_f = st.number_input("Taux sans risque (%)", min_value=0.0, max_value=100.0, value=2.0, step=0.1)
            beta = st.number_input("Bêta de l'entreprise", min_value=0.0, max_value=5.0, value=1.2, step=0.1)

        with col2:
            R_m = st.number_input("Rendement du marché (%)", min_value=-100.0, max_value=100.0, value=8.0, step=0.1)
            R_reel = st.number_input("Rendement réel de l'entreprise (%)", min_value=-100.0, max_value=100.0,
                                     value=12.0, step=0.1)

        # Conversion en décimal
        R_f_decimal = R_f / 100
        R_m_decimal = R_m / 100
        R_reel_decimal = R_reel / 100

        # Calcul du rendement attendu selon CAPM
        R_attendu = R_f_decimal + beta * (R_m_decimal - R_f_decimal)

        # Calcul de l'alpha
        alpha1 = R_reel_decimal - R_attendu
        sector_beta = {
            "Banque / Finance": "≈ 1.00–1.20",
            "Retail / Commerce": "≈ 0.75–1.00",
            "Agroalimentaire": "≈ 0.80–1.10",
            "Industrie": "≈ 0.90–1.20",
            "Énergie": "≈ 1.10–1.40",
            "Santé / Pharma": "≈ 0.90–1.20",
            "Technologies / E‑commerce": "≈ 1.30–1.50"
        }

        with st.expander("💡 Beta sectoriel estimé – Tunisie"):
            for sect, beta in sector_beta.items():
                st.write(f"- **{sect}** : {beta}")

        data = {
            "Secteur d'activité": [
                "Technologies de l'information (SaaS, etc.)",
                "E-commerce / Retail numérique",
                "Biotech / MedTech",
                "Santé / Pharma traditionnelle",
                "Services financiers (banques, assurances)",
                "Immobilier / REIT",
                "Énergie (Oil & Gas)",
                "Energies renouvelables",
                "Automobile",
                "Industrie / Manufacturing",
                "Agroalimentaire",
                "Luxe / Mode",
                "Grande distribution / Supermarchés",
                "Télécoms",
                "Médias & Divertissement",
                "Transport / Logistique",
                "Construction / BTP",
                "Éducation privée / EdTech",
            ],
            "Beta moyen (Europe)": [
                "1.35 – 1.60",
                "1.30 – 1.50",
                "1.50 – 1.80",
                "0.85 – 1.10",
                "1.00 – 1.20",
                "0.70 – 1.00",
                "1.10 – 1.40",
                "1.20 – 1.60",
                "1.10 – 1.30",
                "0.95 – 1.20",
                "0.65 – 0.90",
                "1.00 – 1.25",
                "0.70 – 0.95",
                "0.80 – 1.10",
                "1.10 – 1.40",
                "1.00 – 1.30",
                "0.90 – 1.20",
                "1.10 – 1.35",
            ]
        }

        df_beta = pd.DataFrame(data)

        # Affichage dans un expander
        with st.expander("📊 Afficher les Beta sectoriels moyens (Europe)"):
            st.write("Voici les estimations des facteurs Beta moyens par secteur pour l’Europe :")
            st.dataframe(df_beta, use_container_width=True)
        # Bouton de calcul et nettoyage
        if st.button("📐 Calculer la valorisation"):
            # Nettoyage des chaînes de caractères
            nom_clean = nom.strip().title() if nom else ""
            secteur_clean = secteur.strip().title() if secteur else ""

            stade_clean = stade.strip().title() if stade else ""

            utilisation_fonds = st.session_state.get('utilisation_fonds', '')
            utilisation_fonds_clean = utilisation_fonds.strip().capitalize() if utilisation_fonds else ""

            errors = []
            if not nom_clean:
                errors.append("Le nom de l'entreprise est obligatoire.")
            if secteur == "Autre" and not secteur_clean:
                errors.append("Merci de préciser votre secteur d'activité.")

            if stade == "Autre" and not stade_clean:
                errors.append("Merci de préciser le stade de développement.")
            if nombre_employe < 0:
                errors.append("Le nombre d'employés doit être positif.")
            if annee_creation < 1900 or annee_creation > datetime.datetime.now().year:
                errors.append(f"L'année de création doit être comprise entre 1900 et {datetime.datetime.now().year}.")

            for i in range(3):
                if revenu[i] < 0:
                    errors.append(f"Chiffre d'affaires (Année {i + 1}) ne peut pas être négatif.")

                if ebitda[i] < 0:
                    errors.append(f"EBITDA (Année {i + 1}) ne peut pas être négatif.")
                if fcf[i] < 0:
                    errors.append(f"FCF (Année {i + 1}) ne peut pas être négatif.")

            if errors:
                st.error("⚠️ Erreurs détectées :")
                for e in errors:
                    st.write(f"- {e}")
            else:
                if len(fcf) == 0:
                    st.error("Veuillez saisir au moins un FCF valide.")
                else:
                    total_fcf = future_fcf

                    if methodes["Discounted Cash Flow (DCF)"]:
                        dcf_value = 0
                        for t in range(len(total_fcf)):
                            dcf_value += total_fcf[t] / ((1 + wacc) ** (t + 1))

                        last_fcf = future_fcf[-1]
                        terminal_value = last_fcf * (1 + terminal_growth) / (wacc - terminal_growth)

                        n = len(total_fcf)  # ✅ Inclut FCF historique et projeté
                        terminal_value_actualized = terminal_value / ((1 + wacc) ** n)

                        enterprise_value = dcf_value + terminal_value_actualized





                    if methodes["Discounted Revenue"]:
                        revenus_proj = future_revenues
                        r = wacc
                        g = terminal_growth
                        N = len(revenus_proj)
                        valeur_actualisee = 0
                        for t in range(N):
                            valeur_actualisee += revenus_proj[t] / ((1 + r) ** (t + 1))

                        revenu_terminal = revenus_proj[-1]
                        valeur_terminal = (revenu_terminal * (1 + g)) / (r - g)
                        valeur_terminal_actualisee = valeur_terminal / ((1 + r) ** N)
                        valeur_totale = valeur_actualisee + valeur_terminal_actualisee





                    if methodes["Méthode Actifs Nets Réévalués (ANR)"]:
                        if assets_reevalues > 0:
                            anr_value = assets_reevalues - debts

                        else:
                            st.warning(
                                "⚠️ Veuillez saisir la valeur réévaluée des actifs pour calculer la méthode ANR.")

                    if methodes["Méthode des multiples"]:
                        if len(revenu) >= 3 and len(ebitda) >= 3 and len(resultat_net) >= 3:
                            ca_n = revenu[-1]
                            ebitda_n = ebitda[-1]
                            resultat_net_n = resultat_net[-1]

                            valorisation_ca = multiple_ca * ca_n
                            valorisation_ebitda = multiple_ebitda * ebitda_n
                            valorisation_rn = multiple_resultat_net * resultat_net_n

                            moy_valo = (valorisation_ca + valorisation_ebitda + valorisation_rn) / 3

                        else:
                            st.warning("⚠️ Données financières incomplètes. Méthode des multiples non calculée.")






                    # Pondérations exactes selon ton tableau (en fractions, pas en %)
                    ponderations_par_stade = {
                        "Pré-revenus": {
                            "Discounted Cash Flow (DCF)": 0.00,
                            "Discounted Revenue": 0.00,
                            "Méthode des multiples": 0.08,  # ~0.05 + 0.025
                            "Méthode Actifs Nets Réévalués (ANR)": 0.08,  # ~0.05 + 0.025
                            "Méthode Berkus": 0.84  # 0.45 + 0.45*0.5 = 0.675 (corrigé)
                        },
                  "Early stage": {
        "Discounted Cash Flow (DCF)": 0.29,  # 0.24 + (0.18 * 0.24/0.82)
        "Discounted Revenue": 0.35,          # 0.29 + (0.18 * 0.29/0.82)
        "Méthode des multiples": 0.35,       # 0.29 + (0.18 * 0.29/0.82)
        "Méthode Actifs Nets Réévalués (ANR)": 0.00,
        "Méthode Berkus": 0.00
    },
    "PME post-traction": {
        "Discounted Cash Flow (DCF)": 0.49,  # 0.42 + (0.05 * 0.42/0.89)
        "Discounted Revenue": 0.19,          # 0.16 + (0.05 * 0.16/0.89)
        "Méthode des multiples": 0.30,       # 0.26 + (0.05 * 0.26/0.89)
        "Méthode Actifs Nets Réévalués (ANR)": 0.12,  # 0.11 + (0.05 * 0.11/0.89)
        "Méthode Berkus": 0.00
    },
    "Entreprise traditionnelle": {
        "Discounted Cash Flow (DCF)": 0.25,  # 0.21 + (0.05 * 0.21/0.89)
        "Discounted Revenue": 0.13,          # 0.11 + (0.05 * 0.11/0.89)
        "Méthode des multiples": 0.25,       # 0.21 + (0.05 * 0.21/0.89)
        "Méthode Actifs Nets Réévalués (ANR)": 0.47,  # 0.42 + (0.05 * 0.42/0.89)
        "Méthode Berkus": 0.00
    }
}

                    # Après avoir calculé toutes tes valorisations (enterprise_value, moy_valo, anr_value, valorisation_berkus, valorisation_finale, valeur_totale)
                    # tu récupères la pondération pour le stade choisi :
                    pond = ponderations_par_stade[stade]

                    valos_utilisees = []
                    ponderations_utilisees = []
                    methodes_nom = []
                    if methodes["Discounted Cash Flow (DCF)"]:
                        valos_utilisees.append(enterprise_value)
                        methodes_nom.append("DCF")
                        ponderations_utilisees.append(pond["Discounted Cash Flow (DCF)"])

                    if methodes["Méthode des multiples"] and len(revenu) >= 3 and len(ebitda) >= 3 and len(
                            resultat_net) >= 3:
                        valos_utilisees.append(moy_valo)

                        ponderations_utilisees.append(pond["Méthode des multiples"])

                    if methodes["Méthode Actifs Nets Réévalués (ANR)"] and assets_reevalues > 0:
                        valos_utilisees.append(anr_value)
                        ponderations_utilisees.append(pond["Méthode Actifs Nets Réévalués (ANR)"])

                    if methodes["Méthode Berkus"]:
                        valos_utilisees.append(valorisation_berkus)
                        ponderations_utilisees.append(pond["Méthode Berkus"])



                    if methodes["Discounted Revenue"]:
                        valos_utilisees.append(valeur_totale)
                        ponderations_utilisees.append(pond["Discounted Revenue"])

                    # Calcul de la moyenne pondérée
                    if sum(ponderations_utilisees) == 0:
                        st.error("Veuillez sélectionner au moins une méthode valide avec pondération.")
                    else:
                        valorisation_ponderee = sum(
                            v * p for v, p in zip(valos_utilisees, ponderations_utilisees)) / sum(
                            ponderations_utilisees)

                    # Pondérations personnalisées des critères
                    poids = poids_qualitatifs_dynamiques[secteur][stade]

                    # --- ✅ 3. Normalisation des notes ---
                    notes_normalisees = [(note - 1) / 4 for note in notes]

                    # --- ✅ 4. Score pondéré ---
                    score_pondere = sum(n * p for n, p in zip(notes_normalisees, poids))

                    # --- ✅ 5. Calcul de alpha ---
                    beta = 0.4
                    alpha = beta * (score_pondere - 0.5)
                    alpha = max(min(alpha, 0.3), -0.3)
                    # --- ✅ 6. Ajustement de la valorisation ---

                    valo_finale = valorisation_ponderee * (1 + alpha)
                    st.subheader("📊 Résultats de la valorisation")

                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.metric(label="💰 DCF", value=f"{enterprise_value:,.2f} €")
                        st.metric(label="📈 Discounted Revenue", value=f"{valeur_totale:,.2f} €")

                    with col2:
                        st.metric(label="🧮 Multiples", value=f"{moy_valo:,.2f} €")
                        st.metric(label="🏦 ANR", value=f"{anr_value:,.2f} €")

                    with col3:
                        st.metric(label="🚀 Berkus", value=f"{valorisation_berkus:,.2f} €")
                        st.metric(label="📌 Moyenne pondérée", value=f"{valorisation_ponderee:,.2f} €")
                    # --- ✅ Résumé ---
                    st.markdown("### 🎯 Résultats d'ajustement ")
                    st.write(f"**score pondéré** : {score_pondere:.2f} ")
                    st.write(f"**coefficient d'ajustement** : {alpha * 100:.2f} %")

                    st.metric(label="📈 **Valorisation finale ajustée de l'entreprise**", value=f"{valo_finale:,.2f} €")
                    st.markdown("### 📊 Résultats d'ajustement (Alpha)")
                    st.write(f"**Rendement attendu (CAPM)** : {R_attendu * 100:.2f} %")
                    st.write(f"**Alpha (surperformance)** : {alpha1 * 100:.2f} %")

                    if pond !="Pré-revenus":
                        valeur_ajuste=valorisation_ponderee*(1+alpha1)
                        st.metric(label="📈 **valeur avec ajustement alpha**", value=f"{valeur_ajuste:,.2f} €")

                    st.subheader("📌 Interprétation")

                    if alpha1 > 0.005:
                        st.write("✅ L'entreprise a **surperformé** le marché par rapport au risque pris.")
                    elif alpha1 < -0.005:
                        st.write("⚠️ L'entreprise a **sous-performé** par rapport au rendement attendu.")
                    else:
                        st.write("ℹ️ L'entreprise est **proche du rendement attendu** selon le modèle CAPM.")

                    results = {
                        'enterprise_value': enterprise_value,
                        'valeur_totale': valeur_totale,
                        'moy_valo': moy_valo,
                        'anr_value': anr_value,
                        'valorisation_berkus': valorisation_berkus,
                        'valorisation_ponderee': valorisation_ponderee,
                        'score_pondere': score_pondere,
                        'alpha': alpha,
                        'valo_finale': valo_finale,
                        'R_attendu': R_attendu,
                        'alpha1': alpha1,
                        'pond': stade,
                        'valeur_ajuste': valorisation_ponderee * (1 + alpha1) if stade != "Pré-revenus" else 0
                    }

                    # Générer le PDF
                    pdf = generate_valuation_pdf(
                        nom=nom_clean,
                        secteur=secteur_clean,
                        stade=stade_clean,
                        results=results
                    )

                    # Générer le PDF en mémoire
                    try:
                        pdf_output = pdf.output(dest='S').encode('latin1', 'replace')
                        b64 = base64.b64encode(pdf_output).decode()

                        # Bouton de téléchargement stylisé
                        st.markdown(
                            f"""
                                <a href="data:application/pdf;base64,{b64}" download="valorisation_{nom_clean}.pdf" style="
                                    display: inline-block;
                                    padding: 0.5em 1em;
                                    background-color: #4CAF50;
                                    color: white;
                                    text-decoration: none;
                                    border-radius: 4px;
                                    font-weight: bold;
                                    margin: 10px 0;
                                ">
                                    📄 Télécharger le Rapport Complet (PDF)
                                </a>
                                """,
                            unsafe_allow_html=True
                        )

                    except Exception as e:
                        st.error(f"Erreur lors de la génération du PDF: {str(e)}")
                        st.info("Conseil: Tous les caractères spéciaux ont été automatiquement convertis")

                st.session_state['nom'] = ""
                st.session_state['secteur'] = ""
                st.session_state['industrie'] = ""
                st.session_state['stade'] = ""
                st.session_state['nombre_employe'] = 0





    elif menu == "Modéle ML":
                logo = Image.open("Gemini_Generated_Image_axaz12axaz12axaz.jpg")
                st.image(logo, use_container_width=True)
                st.markdown("---")
                st.title("📈 Prédiction")
                with st.expander("ℹ️ Colonnes nécessaires dans la base de données"):
                    st.markdown("""
                Votre base de données doit contenir **les colonnes suivantes** :

                - 'Annee'
                - `Revenus`
                - `Charges`
                - `Croissance_revenus`
                - `Nombre_employes`
                - `Fondateurs_exp`
                - `Levees_de_fonds`
                - `Stade`
                - `Taille_marche`
                - `Résultat_net`
                - `P/B`
                - `ROE`
                - `ROA`
                - `Marge_net`
                - `Taux_endettement`
                - `EBITDA`
                - `Concurrents`
                - `Croissance_du_secteur`
                - `P/E`
                - `Flux_de_tresorerie`
                - `Tresorerie`
                - `Capitalisation_boursiere`
                - `Secteur`
                - `Pays`
                - `Capitaux_propres`
                - `Total_actifs`
                - `Dette_totale`
                - `Passifs_totaux`
                - `Actifs_totaux`

                ---

                **⚠️ Veuillez vérifier que votre fichier CSV contient bien toutes ces colonnes pour garantir le bon fonctionnement des analyses et valorisations.**
                """)
                fichier = st.file_uploader(
                    "📂 Importer un fichier CSV avec les colonnes requises",
                    type=["csv"])

                st.markdown("""
                        <div class="remarque-box">
                            <p><strong>Rôle de cette interface :</strong></p>
                            <p>Cette section est votre espace dédié à la <strong>Data Science et au Machine Learning</strong>. Vous pouvez :</p>
                            <ul>
                                <li><strong>Importer vos données</strong> pour exploration et visualisation avancée.</li>
                                <li><strong>Choisir et entraîner</strong> un modèle de régression pour prédire la <strong>Capitalisation Boursière</strong>.</li>
                                <li><strong>Analyser les résultats d'entraînement</strong> du modèle (métriques de performance, visualisations des prédictions).</li>
                                <li><strong>Importer de nouvelles features</strong> pour obtenir des prédictions instantanées de la capitalisation boursière.</li>
                            </ul>
                            <p>Après l'analyse et la prédiction, vous pouvez <strong>générer un rapport PDF</strong> synthétisant les performances du modèle et les résultats obtenus.</p>
                        </div>
                        """, unsafe_allow_html=True)

                if fichier is not None:
                    try:
                        df = lire_donnees_csv(fichier)
                        st.write("🧾 Aperçu des données importées :", df)
                        explorer_donnees(df)

                        nbr_null = get_nbr_null(df)
                        if nbr_null > 0:
                            df = clean_data(df)

                        colonnes_object = df.select_dtypes(include='object').columns.tolist()
                        if colonnes_object:
                            df = preprocess(df)

                        y = df['Capitalisation_boursiere']
                        X = df.drop(columns=['Capitalisation_boursiere'])

                        scaler = StandardScaler()
                        X_scaled = scaler.fit_transform(X)

                        # Stocker les colonnes de référence
                        colonnes_reference = X.columns.tolist()

                        X_train, X_test, y_train, y_test = train_test_split(
                            X_scaled, y, test_size=0.2, random_state=42)

                        modeles_disponibles = [
                            'Régression Linéaire',
                            'Arbre de Décision',
                            'Forêt Aléatoire',
                            'XGBoost',
                            'KNN',
                            'Gradient Boosting',
                            'AdaBoost',
                            'CatBoost',  # ➕ Ajouté
                            'LightGBM'  # ➕ Ajouté
                        ]

                        modele_choisi = st.selectbox(
                            "🔧 Choisissez un modèle de prédiction :",
                            modeles_disponibles,
                            index=2
                        )
                        optimiser = st.checkbox("⚙️ Optimiser les hyperparamètres (temps plus long)", value=False)
                        if st.button("🚀 Lancer l'entraînement"):
                            with st.spinner(f"Entraînement du modèle {modele_choisi} en cours..."):
                                if optimiser and modele_choisi in ['LightGBM', 'CatBoost']:
                                    model = get_model(modele_choisi, optimiser=True, X_train=X_train, y_train=y_train)
                                else:
                                    model = get_model(modele_choisi, optimiser=False)
                                    model.fit(X_train, y_train)

                                y_pred = model.predict(X_test)

                                r2 = r2_score(y_test, y_pred)
                                rmse = np.sqrt(mean_squared_error(y_test, y_pred))
                                mae = mean_absolute_error(y_test, y_pred)

                                # Sauvegarde dans session_state
                                st.session_state['model'] = model
                                st.session_state['scaler'] = scaler
                                st.session_state['colonnes_reference'] = colonnes_reference
                                st.session_state['last_r2'] = r2
                                st.session_state['last_rmse'] = rmse
                                st.session_state['last_mae'] = mae

                            st.subheader("📊 Résultats de l'entraînement du modèle :")
                            st.write(f"🔹 Modèle utilisé : {modele_choisi}")
                            st.write(f"🔹 Coefficient de détermination R² : {r2:.3f}")
                            st.write(f"🔹 Erreur quadratique moyenne (RMSE) : {rmse:,.2f}")
                            st.write(f"🔹 Erreur absolue moyenne (MAE) : {mae:,.2f}")

                            fig, ax = plt.subplots()
                            ax.scatter(y_test, y_pred, alpha=0.3)
                            ax.plot([y.min(), y.max()], [y.min(), y.max()], 'r--')
                            ax.set_xlabel('Valeurs Réelles')
                            ax.set_ylabel('Prédictions')
                            ax.set_title('Valeurs Réelles vs Prédictions')
                            st.pyplot(fig)
                            importances = model.feature_importances_
                            features = X.columns
                            df_importance = pd.DataFrame({"Feature": features, "Importance": importances})
                            df_importance = df_importance.sort_values(by="Importance", ascending=False)
                            st.bar_chart(df_importance.set_index("Feature"))



                        st.divider()
                        st.subheader("🔮 Faire une prédiction")

                        with st.form("prediction_form"):
                            st.write("Renseignez les caractéristiques de la startup :")

                            col1, col2 = st.columns(2)

                            with col1:
                                revenus = st.number_input("Revenus (M$)", min_value=0.0, value=10.0)
                                charges = st.number_input("Charges (M$)", min_value=0.0, value=8.0)
                                croissance = st.number_input("Croissance revenus (%)", min_value=0, value=30)
                                employes = st.number_input("Nombre d'employés", min_value=1, value=50)
                                exp_fondateurs = st.number_input("Expérience fondateurs (ans)", min_value=0, value=5)
                                levees_fonds = st.number_input("Levées de fonds (M$)", min_value=0.0, value=5.0)
                                taille_marche = st.number_input("Taille de marché (M$)", min_value=0, value=1000)

                            with col2:
                                resultat_net = st.number_input("Résultat net (M$)", value=1.0)
                                pb = st.number_input("P/B", min_value=0.0, value=1.5)
                                roe = st.number_input("ROE (%)", value=10.0)
                                ebitda = st.number_input("EBITDA (M$)", value=2.0)
                                secteur = st.selectbox("Secteur",
                                                       options=df['Secteur'].unique() if 'Secteur' in df.columns else [
                                                           'Tech', 'Fintech', 'Healthtech'])
                                pays = st.selectbox("Pays",
                                                    options=df['Pays'].unique() if 'Pays' in df.columns else ['USA',
                                                                                                              'UK',
                                                                                                              'France'])
                                stade = st.selectbox("Stade",
                                                     options=df['Stade'].unique() if 'Stade' in df.columns else ['Seed',
                                                                                                                 'Série A',
                                                                                                                 'Série B'])

                            soumettre = st.form_submit_button("Prédire la capitalisation boursière")

                        if soumettre:
                            if 'model' in st.session_state and 'scaler' in st.session_state and 'colonnes_reference' in st.session_state:
                                input_data = {
                                    'Annee': [2023],
                                    'Revenus': [revenus],
                                    'Charges': [charges],
                                    'Croissance_revenus': [croissance],
                                    'Nombre_employes': [employes],
                                    'Fondateurs_exp': [exp_fondateurs],
                                    'Levees_de_fonds': [levees_fonds],
                                    'Stade': [stade],
                                    'Taille_marche': [taille_marche],
                                    'Résultat_net': [resultat_net],
                                    'P/B': [pb],
                                    'ROE': [roe],
                                    'EBITDA': [ebitda],
                                    'Secteur': [secteur],
                                    'Pays': [pays],
                                    'ROA': [5.0],
                                    'Marge_net': [10.0],
                                    'Taux_endettement': [1.0],
                                    'Concurrents': [10],
                                    'Croissance_du_secteur': [15],
                                    'Flux_de_tresorerie': [1.0],
                                    'Tresorerie': [5.0],
                                    'Capitaux_propres': [50],
                                    'Total_actifs': [100],
                                    'Dette_totale': [50],
                                    'P/E': [None]
                                }

                                # Créer un dictionnaire simplifié pour l'affichage dans le PDF
                                input_features_display = {
                                    'Revenus (M$)': revenus,
                                    'Charges (M$)': charges,
                                    'Croissance revenus (%)': croissance,
                                    'Nombre employés': employes,
                                    'Expérience fondateurs (ans)': exp_fondateurs,
                                    'Levées de fonds (M$)': levees_fonds,
                                    'Taille de marché (M$)': taille_marche,
                                    'Résultat net (M$)': resultat_net,
                                    'P/B': pb,
                                    'ROE (%)': roe,
                                    'EBITDA (M$)': ebitda,
                                    'Secteur': secteur,
                                    'Pays': pays,
                                    'Stade': stade
                                }

                                df_input = pd.DataFrame(input_data)

                                try:
                                    prediction = faire_prediction(
                                        st.session_state['model'],
                                        st.session_state['scaler'],
                                        df_input,
                                        st.session_state['colonnes_reference']
                                    )
                                    st.success(f"🏦 La capitalisation boursière prédite est : {prediction:,.2f} M$")
                                    ratio = prediction / revenus if revenus > 0 else 0
                                    st.write(f"📈 Ratio Capitalisation/Revenus : {ratio:.2f}")

                                    # Bouton pour générer le PDF
                                    pdf_buffer = gener_pdf1(
                                        modele_choisi,
                                        {
                                            'r2': st.session_state['last_r2'],
                                            'rmse': st.session_state['last_rmse'],
                                            'mae': st.session_state['last_mae']
                                        },
                                        input_features_display,
                                        prediction
                                    )

                                    st.download_button(
                                        label="⬇️ Télécharger le rapport PDF",
                                        data=pdf_buffer,
                                        file_name="rapport_prediction.pdf",
                                        mime="application/pdf"
                                    )

                                except Exception as e:
                                    st.error(f"Erreur lors de la prédiction : {str(e)}")
                            else:
                                st.error("Veuillez d'abord entraîner le modèle.")

                    except Exception as e:
                        st.error(f"❌ Erreur lors de l'analyse du fichier : {e}")

    elif menu=="Customer Segmentation":
        st.set_page_config(page_title="Segmentation Client", layout="wide")
        logo = Image.open("Gemini_Generated_Image_axaz12axaz12axaz.jpg")
        st.image(logo, use_container_width=True)
        st.markdown("---")
        st.title("🧠 Application de Segmentation Client")
        with st.expander("ℹ️ Colonnes nécessaires dans la base de données"):
            st.markdown("""
        Votre base de données doit contenir **les colonnes suivantes** :

        - "Revenu annuel (k$)"
        - "Montant moyen des achats (k$)"
        - "Fréquence d’achat (par mois)"
        - "Spending Score (1-100)"

        ---

        **⚠️ Veuillez vérifier que votre fichier CSV contient bien toutes ces colonnes pour garantir le bon fonctionnement des analyses et valorisations.**
        """)

        fichier = st.file_uploader("📂 Importer un fichier CSV client", type="csv")
        st.markdown("""
        <div class="remarque-box">
            <p><strong>Rôle de cette interface :</strong></p>
            <p>Cette section est dédiée à la <strong>segmentation de vos clients</strong> pour une meilleure compréhension de votre base de données et des stratégies marketing ciblées.</p>
            <p>En important vos données clients, cette interface vous permettra de :</p>
            <ul>
                <li><strong>Analyser et visualiser</strong> les caractéristiques clés de vos clients.</li>
                <li><strong>Identifier des groupes de clients distincts</strong> (segments) basés sur leurs comportements et leurs attributs.</li>
                <li>Obtenir des informations précieuses pour personnaliser vos <strong>offres, communications et stratégies de fidélisation</strong>.</li>
                <li>Comprendre la <strong>distribution et les spécificités</strong> de chaque segment client.</li>
            </ul>
            <p>Après l'analyse, vous pourrez télécharger les résultats de la segmentation, incluant une affectation de segment pour chaque client, dans un rapport détaillé.</p>
        </div>
        """, unsafe_allow_html=True)
        if fichier:
            try:
                df = read_csv_cust(fichier)
                st.success("✅ Fichier chargé avec succès !")
                explorer_donnes_cus(df)
                if get_is_null(df) > 0:
                    st.warning("⚠️ Des valeurs manquantes détectées. Nettoyage en cours...")
                    df = clean_cust(df)
                df_encoded = encoder_colonnes_cat(df)

                scaler = StandardScaler()
                df_scaled = scaler.fit_transform(df_encoded)
                pca_full = PCA()
                pca_full.fit(df_scaled)
                exp_var_cumsum = np.cumsum(pca_full.explained_variance_ratio_)

                n_optimal_components = np.argmax(exp_var_cumsum >= 0.95) + 1

                df_pca = pca_full.transform(df_scaled)[:, :n_optimal_components]

                inertia = []
                silhouette = []
                K_range = range(2, 11)
                for k in K_range:
                    model = KMeans(n_clusters=k, random_state=42)
                    labels = model.fit_predict(df_pca)
                    inertia.append(model.inertia_)
                    silhouette.append(silhouette_score(df_pca, labels))

                k_best = K_range[np.argmax(silhouette)]
                st.success(f"🎯 Nombre optimal de clusters basé sur le Silhouette Score : **{k_best}**")
                st.subheader("📌 Résultat du clustering final")
                final_labels, centers, final_score = kmeans_cluster(df_pca, n_clusters=k_best)
                df['Cluster'] = final_labels
                st.write(df.head())
                st.success(f"Score de silhouette final : **{final_score:.3f}**")
                kmeans_model = KMeans(n_clusters=k_best, random_state=42)
                kmeans_model.fit(df_scaled)
                y_kmeans = kmeans_model.labels_
                colonnes = df.select_dtypes(include=["float","int64"]).columns.tolist()
                col11 = st.selectbox("Choisissez la 1ère colonne pour l'axe X (2D)", colonnes, key="x2d")
                col21 = st.selectbox("Choisissez la 2ème colonne pour l'axe Y (2D)", colonnes, key="y2d")
                fig2d = plt.figure(figsize=(10, 6))
                plt.scatter(df.loc[y_kmeans == 0, col11], df.loc[y_kmeans == 0, col21], c="red", label="cluster 0")
                plt.scatter(df.loc[y_kmeans == 1, col11], df.loc[y_kmeans == 1, col21], c="blue", label="cluster 1")
                plt.xlabel(col11)
                plt.ylabel(col21)
                plt.title("Visualisation 2D des clusters")
                plt.legend()
                st.pyplot(fig2d)
                col1 = st.selectbox("Choisissez la 1ère colonne pour l'axe X (3D)", colonnes, key="x3d")
                col2 = st.selectbox("Choisissez la 2ème colonne pour l'axe Y (3D)", colonnes, key="y3d")
                col3 = st.selectbox("Choisissez la 3ème colonne pour l'axe Z (3D)", colonnes, key="z3d")
                fig3d = plt.figure(figsize=(7, 7))
                ax = fig3d.add_subplot(111, projection='3d')
                ax.scatter(df.loc[y_kmeans == 0, col1], df.loc[y_kmeans == 0, col2], df.loc[y_kmeans == 0, col3],
                           c="red", label="cluster 0")
                ax.scatter(df.loc[y_kmeans == 1, col1], df.loc[y_kmeans == 1, col2], df.loc[y_kmeans == 1, col3],
                           c="blue", label="cluster 1")
                ax.set_xlabel(col1)
                ax.set_ylabel(col2)
                ax.set_zlabel(col3)
                ax.set_title("Visualisation 3D des clusters")
                ax.legend()
                st.pyplot(fig3d)
                pdf_data = generate_pdf(fig2d, fig3d, k_best, final_score)
                b64 = base64.b64encode(pdf_data).decode()
                href = f'<a href="data:application/octet-stream;base64,{b64}" download="rapport_clustering.pdf">📄 Télécharger le rapport PDF</a>'
                st.markdown(href, unsafe_allow_html=True)



            except ValueError as e:
                st.error(f"Erreur : {e}")

    elif menu == "Analyse des données":
        st.set_page_config(page_title="Analyse des données", layout="wide")
        logo = Image.open("Gemini_Generated_Image_axaz12axaz12axaz.jpg")
        st.image(logo, use_container_width=True)  # ou width=150 selon ta mise en page
        st.markdown("---")
        st.title("🧠 Analyse des données")
        fichier = st.file_uploader("📂 Importer un fichier CSV client", type="csv")

        st.markdown("""
        <div class="remarque-box">
            <p><strong>Rôle de cette interface :</strong></p>
            <p>Cette section est votre espace dédié à la <strong>Data Science et au Machine Learning</strong>. Vous pouvez :</p>
            <ul>
                <li><strong>Importer votre base de données</strong> pour une analyse exploratoire complète.</li>
                <li>Réaliser une <strong>analyse des données approfondie</strong> à l'aide de visualisations telles que des courbes, des barplots, des box plots, et d'autres outils de visualisation .</li>
            </ul>
            <p>Après l'analyse et la prédiction, vous pouvez <strong>générer un rapport PDF</strong> synthétisant  les résultats obtenus.</p>
        </div>
        """, unsafe_allow_html=True)
        if fichier is not None:
            try:
                df = explorer_data(fichier)
                st.success("✅ Fichier chargé avec succès !")
                hist_plot(df)
                box_plot(df)
                corr(df)
                pie_plot(df)
                scatter(df)
                bar_plot(df)
                pivot_heatmap(df)
                visualisation_personnalisee(df)


                # 📥 Bouton pour générer et télécharger le PDF
                st.markdown("---")
                st.subheader("📄 Exporter les graphiques en PDF")
                if st.button("🧾 Générer le rapport PDF"):
                    pdf_buffer = generer_pdf(df)
                    st.download_button(
                        label="⬇️ Télécharger le PDF",
                        data=pdf_buffer,
                        file_name="rapport_analyses.pdf",
                        mime="application/pdf"
                    )
            except ValueError as e:
                raise ValueError(f"Erreur : {e}")
    elif menu == "Pricing et Décision":
        afficher_dashboard()


if __name__ == "_main_":
    st.set_page_config(page_title="Valorisation Boursière", layout="wide")
    page_user()