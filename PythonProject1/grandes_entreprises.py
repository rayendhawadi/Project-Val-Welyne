import streamlit as st
import yfinance as yf
import altair as alt
import pandas as pd
from mongo_utils import save_valuation_history


def get_financial_data(ticker):
    stock = yf.Ticker(ticker)
    info = stock.info

    # Certaines données peuvent être manquantes, on utilise get avec fallback None
    current_price = info.get("currentPrice")
    market_cap = info.get("marketCap")
    fcf = info.get("freeCashflow")
    company_name = info.get("shortName", ticker)

    return {
        "current_price": current_price,
        "market_cap": market_cap,
        "fcf": fcf,
        "company_name": company_name
    }


def calculate_dcf(fcf, r=0.08, g=0.05):
    if fcf is None or r <= g:
        return None
    return fcf / (r - g)


def valuation_advice(market_cap, dcf_value):
    if dcf_value is None or market_cap is None:
        return "Données insuffisantes pour l'analyse"
    if market_cap < dcf_value:
        return "Opportunité d'achat (sous-évaluation)"
    elif market_cap > dcf_value:
        return "Attention : surévaluation potentielle"
    else:
        return "Valorisation équilibrée"


def plot_valuation(market_cap, dcf_value):
    data = pd.DataFrame({
        "Type": ["Valeur Boursière", "Valeur Fondamentale"],
        "Valeur (Md USD)": [market_cap / 1e9 if market_cap else 0, dcf_value / 1e9 if dcf_value else 0]
    })

    chart = alt.Chart(data).mark_bar().encode(
        x='Type',
        y='Valeur (Md USD)',
        color='Type'
    ).properties(
        width=400,
        height=300,
        title="Comparaison Valeur Boursière vs Fondamentale"
    )

    st.altair_chart(chart)


def page_grandes_entreprises(user_email):
    st.title("Analyse des Grandes Entreprises")

    ticker = st.text_input("Entrez le ticker boursier (ex: AAPL, MSFT, TSLA)")

    if st.button("Analyser"):
        if not ticker:
            st.warning("Veuillez saisir un ticker.")
            return

        with st.spinner("Récupération des données..."):
            data = get_financial_data(ticker.upper())

        if data["market_cap"] is None:
            st.error("Ticker invalide ou données manquantes.")
            return

        st.write(f"**Entreprise :** {data['company_name']}")
        st.write(f"**Prix actuel :** {data['current_price']} USD")
        st.write(f"**Capitalisation boursière :** {data['market_cap']:,} USD")
        st.write(f"**Free Cash Flow (FCF) :** {data['fcf']} USD")

        dcf_value = calculate_dcf(data["fcf"])
        st.write(
            f"**Valeur fondamentale estimée (DCF) :** {dcf_value:,} USD" if dcf_value else "Valeur fondamentale non calculable.")

        advice = valuation_advice(data["market_cap"], dcf_value)
        st.info(advice)

        plot_valuation(data["market_cap"], dcf_value)

        # Enregistrer dans MongoDB l’historique
        if st.button("Enregistrer cette valorisation"):
            save_valuation_history(
                nom=data["company_name"],
                ticker=ticker.upper(),
                dcf_value=dcf_value,
                market_cap=data["market_cap"],
                utilisateur=user_email
            )
            st.success("Historique enregistré avec succès !")
