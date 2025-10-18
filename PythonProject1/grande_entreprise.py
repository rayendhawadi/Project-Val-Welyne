import streamlit as st
import yfinance as yf
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime
from fpdf import FPDF
import numpy as np
import requests # Gardé car présent dans votre code original, même si non utilisé directement ici
import json # Gardé car présent dans votre code original, même si non utilisé directement ici


# --- Fonctions Utilitaires (Dupliquées ici selon votre demande) ---
# Ces fonctions sont nécessaires pour le fonctionnement de cette page et sont incluses directement ici.
# Si ces fonctions sont utilisées dans d'autres pages (startup.py, historique.py, dashboard.py),
# elles devront être DUPLIQUÉES dans chacun de ces fichiers également.

def dcf_valuation(cash_flows, discount_rate=0.1, terminal_growth=0.02, periods=5):
    npv = 0
    for t in range(1, periods + 1):
        npv += cash_flows[t - 1] / ((1 + discount_rate) ** t)
    terminal_value = cash_flows[-1] * (1 + terminal_growth) / (discount_rate - terminal_growth)
    npv += terminal_value / ((1 + discount_rate) ** periods)
    return npv

def afficher_courbe_pe(ticker):
    try:
        stock = yf.Ticker(ticker)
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

def afficher_courbe_pb(ticker):
    try:
        stock = yf.Ticker(ticker)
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

def generate_pdf_report(ticker, dcf_value, market_value, pe_ratio, pb_ratio, ev, roe, debt_equity, advice):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    # Titre du rapport
    pdf.cell(200, 10, txt=f"Rapport de valorisation - {ticker}", ln=True, align='C')
    pdf.ln(10)

    # Date du rapport
    pdf.cell(200, 10, txt=f"Date du rapport : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True)
    pdf.ln(10)

    # Section 1: Données fondamentales
    pdf.set_font("Arial", size=12, style='B')
    pdf.cell(200, 10, txt="1. Données fondamentales", ln=True)
    pdf.set_font("Arial", size=12)

    pdf.cell(200, 10, txt=f"Valeur fondamentale (DCF) estimée : {dcf_value if dcf_value else 'N/A'}", ln=True)
    pdf.cell(200, 10, txt=f"Valeur boursière actuelle : {market_value if market_value else 'N/A'}", ln=True)
    pdf.cell(200, 10, txt=f"Ratio P/E : {pe_ratio if pe_ratio else 'N/A'}", ln=True)
    pdf.cell(200, 10, txt=f"Ratio P/B : {pb_ratio if pb_ratio else 'N/A'}", ln=True)
    pdf.cell(200, 10, txt=f"Valeur d'entreprise (EV) : {ev if ev else 'N/A'}", ln=True)
    pdf.cell(200, 10, txt=f"Rentabilité des capitaux propres (ROE) : {roe if roe else 'N/A'}", ln=True)
    pdf.cell(200, 10, txt=f"Ratio Dette / Capitaux propres : {debt_equity if debt_equity else 'N/A'}", ln=True)
    pdf.ln(10)

    # Section 2: Graphiques
    pdf.set_font("Arial", size=12, style='B')
    pdf.cell(200, 10, txt="2. Visualisations graphiques", ln=True)
    pdf.set_font("Arial", size=12)

    try:
        # Graphique historique des prix
        stock = yf.Ticker(ticker)
        hist = stock.history(period="1y")
        if not hist.empty:
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.plot(hist.index, hist['Close'])
            ax.set_title(f"Historique des prix - {ticker}")
            ax.set_xlabel("Date")
            ax.set_ylabel("Prix (USD)")
            plt.tight_layout()
            plt.savefig("price_history.png")
            pdf.image("price_history.png", x=10, w=180)
            pdf.ln(5)

        # Graphique P/E
        eps_ttm = stock.info.get("trailingEps", None)
        if eps_ttm and eps_ttm != 0:
            hist_pe = stock.history(period="1y", interval="1mo")
            if not hist_pe.empty:
                hist_pe["P/E"] = hist_pe["Close"] / eps_ttm
                fig, ax = plt.subplots(figsize=(8, 4))
                ax.plot(hist_pe.index, hist_pe["P/E"])
                ax.set_title(f"Historique du ratio P/E - {ticker}")
                ax.set_xlabel("Date")
                ax.set_ylabel("Ratio P/E")
                plt.tight_layout()
                plt.savefig("pe_history.png")
                pdf.image("pe_history.png", x=10, w=180)
                pdf.ln(5)

        # Graphique P/B
        book_value = stock.info.get("bookValue", None)
        if book_value and book_value != 0:
            hist_pb = stock.history(period="1y", interval="1mo")
            if not hist_pb.empty:
                hist_pb["P/B"] = hist_pb["Close"] / book_value
                fig, ax = plt.subplots(figsize=(8, 4))
                ax.plot(hist_pb.index, hist_pb["P/B"])
                ax.set_title(f"Historique du ratio P/B - {ticker}")
                ax.set_xlabel("Date")
                ax.set_ylabel("Ratio P/B")
                plt.tight_layout()
                plt.savefig("pb_history.png")
                pdf.image("pb_history.png", x=10, w=180)
                pdf.ln(5)
    except Exception as e:
        pdf.cell(200, 10, txt=f"Erreur lors de la génération des graphiques : {str(e)}", ln=True)

    # Section 3: Analyse et recommandation
    pdf.set_font("Arial", size=12, style='B')
    pdf.cell(200, 10, txt="3. Analyse et recommandation", ln=True)
    pdf.set_font("Arial", size=12)

    pdf.multi_cell(0, 10, txt=f"Recommandation : {advice}")
    pdf.ln(5)

    # Section 4: Remarques supplémentaires
    pdf.set_font("Arial", size=12, style='B')
    pdf.cell(200, 10, txt="4. Remarques complémentaires", ln=True)
    pdf.set_font("Arial", size=12)

    remarks = [
        "1. Les valeurs DCF sont sensibles aux hypothèses de taux d'actualisation et de croissance terminale.",
        "2. Les ratios sectoriels peuvent varier selon les conditions du marché.",
        "3. Les données historiques ne garantissent pas les performances futures.",
        "4. Consultez un conseiller financier avant toute décision d'investissement."
    ]

    for remark in remarks:
        pdf.multi_cell(0, 10, txt=remark)

    # Pied de page
    pdf.ln(10)
    pdf.set_font("Arial", size=8, style='I')
    pdf.cell(0, 10, txt="Ce rapport a été généré automatiquement. Les données peuvent être sujettes à des erreurs.",
             ln=True, align='C')

    return pdf.output(dest='S').encode('latin1')

def evaluate_top_percentile(company_ticker, all_company_data, metric_name, higher_is_better=True, percentile_target=0.20):
    valid_companies = []
    for ticker, data in all_company_data.items():
        if metric_name in data and data[metric_name] is not None and not pd.isna(data[metric_name]):
            valid_companies.append({'ticker': ticker, 'value': data[metric_name]})

    if not valid_companies or len(valid_companies) < 2:
        return False, f"Pas assez de données valides ou de comparables pour '{metric_name}'."

    sorted_companies = sorted(valid_companies, key=lambda x: x['value'], reverse=higher_is_better)

    target_rank = -1
    for i, company in enumerate(sorted_companies):
        if company['ticker'] == company_ticker:
            target_rank = i + 1
            break

    if target_rank == -1:
        return False, f"La société cible n'a pas de données valides pour '{metric_name}'."

    total_companies = len(sorted_companies)
    current_percentile = (target_rank / total_companies)

    value_format = "{:.2f}"
    if metric_name in ["Marge Nette", "Croissance CA (3 ans)", "ROE"]:
        value_format = "{:.2%}"
    elif metric_name == "Chiffre d'Affaires Annuel":
        value_format = "${:,.2f}"

    target_value_display = value_format.format(all_company_data[company_ticker].get(metric_name))

    if current_percentile <= percentile_target:
        return True, f"**{company_ticker}** ({target_value_display}) est dans le **top {int(percentile_target * 100)}%** ({target_rank}/{total_companies}) pour la **{metric_name}**."
    else:
        return False, f"{company_ticker} n'est pas dans le top {int(percentile_target * 100)}% pour la **{metric_name}** ({target_rank}/{total_companies})."


# --- Fonction de la page Grande Entreprise ---
def grande_entreprise_page():
    st.header("Valoriser Grande Entreprise")

    ticker = st.text_input("Entrez le ticker de la société (ex: AAPL, MSFT)").upper()

    show_thresholds = st.checkbox("Définir des seuils personnalisés")

    seuil_price = 0
    seuil_shares = 0
    seuil_market_cap = 0
    seuil_pe = None
    seuil_pb = None
    seuil_roe = None
    seuil_ps = None
    seuil_pfcf = None

    if show_thresholds:
        st.subheader("Définir vos seuils personnalisés")
        seuil_price = st.number_input("Seuil minimum du prix de l'action ($)", min_value=0.0)
        seuil_shares = st.number_input("Seuil minimum du nombre d'actions en circulation", min_value=0)
        seuil_market_cap = st.number_input("Seuil minimum de la capitalisation boursière ($)", min_value=0.0)
        seuil_pe = st.number_input("Seuil maximum du ratio P/E", min_value=0.0)
        seuil_pb = st.number_input("Seuil maximum du ratio P/B", min_value=0.0)
        seuil_roe = st.number_input("Seuil minimum du ROE (%)", min_value=0.0)
        seuil_ps = st.number_input("Seuil maximum du ratio P/S", min_value=0.0)
        seuil_pfcf = st.number_input("Seuil maximum du ratio P/FCF", min_value=0.0)

    if ticker:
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


            if not current_price or not market_cap:
                st.error("Impossible de récupérer les données essentielles pour ce ticker. Veuillez vérifier le symbole.")
                return

            st.subheader(f"Données Clés pour {ticker}")
            st.write(f"Prix Actuel de l'Action : ${current_price:,.2f}")
            st.write(f"Capitalisation Boursière : ${market_cap:,.2f}")

            pe_ratio = current_price / eps if eps and eps != 0 else None
            if pe_ratio is not None:
                st.write(f"Ratio Price to Earnings (P/E) : {pe_ratio:.2f}")
            else:
                st.write("Ratio Price to Earnings (P/E) : N/A")

            pb_ratio = current_price / book_value if book_value and book_value != 0 else None
            if pb_ratio is not None:
                st.write(f"Ratio Price to Book (P/B) : {pb_ratio:.2f}")
            else:
                st.write("Ratio Price to Book (P/B) : N/A")

            ev = (market_cap + total_debt - cash) if market_cap and total_debt is not None and cash is not None else None
            if ev is not None:
                st.write(f"Enterprise Value (EV) : ${ev:,.2f}")
            else:
                st.write("Enterprise Value (EV) : N/A")

            roe = (net_income / total_equity) if net_income is not None and total_equity and total_equity != 0 else None
            if roe is not None:
                st.write(f"Return on Equity (ROE) : {roe:.2%}")
            else:
                st.write("Return on Equity (ROE) : N/A")

            debt_equity = (total_debt / total_equity) if total_debt is not None and total_equity and total_equity != 0 else None
            if debt_equity is not None:
                st.write(f"Ratio Dette / Capitaux propres : {debt_equity:.2f}")
            else:
                st.write("Ratio Dette / Capitaux propres : N/A")

            net_margin = (net_income / revenue * 100) if net_income is not None and revenue and revenue != 0 else None
            if net_margin is not None:
                st.write(f"Marge Nette : {net_margin:.2f}%")
            else:
                st.write("Marge Nette : N/A")

            ps_ratio = (market_cap / revenue) if market_cap is not None and revenue and revenue != 0 else None
            if ps_ratio is not None:
                st.write(f"Ratio Price-to-Sales (P/S) : {ps_ratio:.2f}")
            else:
                st.write("Ratio Price-to-Sales (P/S) : N/A")

            fcf = calculate_fcf(ticker)
            pfcf_ratio = (market_cap / fcf) if market_cap is not None and fcf and fcf != 0 else None
            if pfcf_ratio is not None:
                st.write(f"Ratio Price-to-Free Cash Flow (P/FCF) : {pfcf_ratio:.2f}")
            else:
                st.write("Ratio Price-to-Free Cash Flow (P/FCF) : N/A")


            if show_thresholds:
                st.subheader("Alertes sur les seuils")
                if current_price < seuil_price:
                    st.warning(f"Le prix actuel (${current_price:.2f}) est inférieur au seuil défini (${seuil_price:.2f}).")
                if shares_outstanding is not None and shares_outstanding < seuil_shares:
                    st.warning(f"Le nombre d'actions en circulation ({shares_outstanding:,}) est inférieur au seuil défini ({seuil_shares:,}).")
                if market_cap is not None and market_cap < seuil_market_cap:
                    st.warning(f"La capitalisation boursière (${market_cap:,.2f}) est inférieure au seuil défini (${seuil_market_cap:,.2f}).")
                if pe_ratio is not None and seuil_pe is not None and pe_ratio > seuil_pe:
                    st.warning(f"Le ratio P/E ({pe_ratio:.2f}) est supérieur au seuil défini ({seuil_pe:.2f}).")
                if pb_ratio is not None and seuil_pb is not None and pb_ratio > seuil_pb:
                    st.warning(f"Le ratio P/B ({pb_ratio:.2f}) est supérieur au seuil défini ({seuil_pb:.2f}).")
                if roe is not None and seuil_roe is not None and (roe * 100) < seuil_roe:
                    st.warning(f"Le ROE ({roe:.2%}) est inférieur au seuil défini ({seuil_roe:.2f}%).")
                if ps_ratio is not None and seuil_ps is not None and ps_ratio > seuil_ps:
                    st.warning(f"Le ratio P/S ({ps_ratio:.2f}) est supérieur au seuil défini ({seuil_ps:.2f}).")
                if pfcf_ratio is not None and seuil_pfcf is not None and pfcf_ratio > seuil_pfcf:
                    st.warning(f"Le ratio P/FCF ({pfcf_ratio:.2f}) est supérieur au seuil défini ({seuil_pfcf:.2f}).")


            st.subheader("Historique des performances")
            col1, col2 = st.columns(2)

            with col1:
                st.write("Historique du prix de l'action sur 12 mois")
                hist = stock.history(period="1y")
                if not hist.empty:
                    fig, ax = plt.subplots(figsize=(10, 4))
                    ax.plot(hist.index, hist['Close'])
                    st.pyplot(fig)
                else:
                    st.warning("Pas de données historiques de prix disponibles.")

            with col2:
                if shares_outstanding:
                    st.write("Capitalisation boursière historique")
                    hist['MarketCap'] = hist['Close'] * shares_outstanding
                    fig2, ax2 = plt.subplots(figsize=(10, 4))
                    ax2.plot(hist.index, hist['MarketCap'], color='orange')
                    st.pyplot(fig2)
                else:
                    st.warning("Nombre d'actions en circulation non disponible pour calculer la capitalisation historique.")

            st.subheader("Visualisation P/E sur 12 mois")
            afficher_courbe_pe(ticker)

            st.subheader("Visualisation P/B sur 12 mois")
            afficher_courbe_pb(ticker)

            st.subheader("Choisissez la méthode de valorisation")
            method = st.radio("Méthode :", ["DCF", "Multiples", "Comparaison"])

            advice = ""
            dcf_value = None

            if method == "DCF":
                st.markdown("#### Valorisation par Discounted Cash Flow (DCF)")
                initial_fcf_dcf = st.number_input("Flux de trésorerie disponible (FCF) de l'année en cours ($)", min_value=0.0)
                growth_rate_dcf = st.slider("Taux de croissance annuel des FCF (%)", min_value=0.0, max_value=10.0, value=5.0) / 100
                discount_rate_dcf = st.slider("Taux d'actualisation (WACC) (%)", min_value=5.0, max_value=20.0, value=10.0) / 100
                terminal_growth_dcf = st.slider("Taux de croissance terminale (%)", min_value=0.0, max_value=5.0, value=2.0) / 100
                periods_dcf = st.slider("Nombre d'années de projection explicite", min_value=3, max_value=10, value=5)

                cash_flows = [initial_fcf_dcf * ((1 + growth_rate_dcf) ** i) for i in range(periods_dcf)]
                dcf_value = dcf_valuation(cash_flows, discount_rate=discount_rate_dcf, terminal_growth=terminal_growth_dcf, periods=periods_dcf)

                st.write(f"Valeur fondamentale estimée (DCF) : ${dcf_value:,.2f}")
                st.write(f"Capitalisation boursière actuelle : ${market_cap:,.2f}")

                if dcf_value > market_cap:
                    advice = "La valeur fondamentale estimée est supérieure à la capitalisation boursière actuelle. Potentielle sous-évaluation."
                    st.success(advice)
                else:
                    advice = "La capitalisation boursière actuelle est supérieure à la valeur fondamentale estimée. Potentielle surévaluation."
                    st.warning(advice)

            elif method == "Multiples":
                st.markdown("#### Valorisation par Multiples")
                st.write(f"Ratio P/E : {pe_ratio:.2f}" if pe_ratio else "N/A")
                st.write(f"Ratio P/B : {pb_ratio:.2f}" if pb_ratio else "N/A")
                st.write(f"Ratio P/S : {ps_ratio:.2f}" if ps_ratio else "N/A")
                st.write(f"Ratio P/FCF : {pfcf_ratio:.2f}" if pfcf_ratio else "N/A")
                st.write(f"Marge Nette : {net_margin:.2f}%" if net_margin is not None else "N/A")
                st.write(f"ROE : {roe:.2%}" if roe is not None else "N/A")

                advice = "Cette méthode fournit une vue comparative rapide. Il est essentiel de la coupler avec une analyse des comparables et des normes sectorielles pour une conclusion significative."
                st.info(advice)

            else:  # Comparaison
                st.markdown("#### Comparaison avec les Concurrents et la Moyenne Sectorielle")
                comps_input = st.text_input("Entrez les tickers des comparables (séparés par des virgules, ex: MSFT,GOOGL,AMZN)")
                sector_averages = get_sector_averages(ticker)

                if comps_input:
                    comps = [c.strip().upper() for c in comps_input.split(",") if c.strip() and c.strip() != ticker]

                    metrics_ratios = ["P/E", "P/B", "P/S", "P/FCF"]
                    metrics_profitability = ["Marge Nette", "ROE"]
                    metrics_growth = ["Croissance CA (3 ans)"]
                    metrics_size = ["Chiffre d'Affaires Annuel"]

                    all_metrics_display_order = metrics_ratios + metrics_profitability + metrics_growth + metrics_size

                    target_revenue_cagr = calculate_revenue_cagr(ticker)

                    target_data = {
                        "P/E": pe_ratio,
                        "P/B": pb_ratio,
                        "Marge Nette": net_margin,
                        "Chiffre d'Affaires Annuel": revenue,
                        "Croissance CA (3 ans)": target_revenue_cagr,
                        "P/S": ps_ratio,
                        "P/FCF": pfcf_ratio,
                        "ROE": roe
                    }

                    sector_data_values = {
                        "P/E": sector_averages['pe'],
                        "P/B": sector_averages['pb'],
                        "Marge Nette": sector_averages['net_margin'],
                        "Chiffre d'Affaires Annuel": sector_averages['avg_revenue_billions'] * 1_000_000_000 if sector_averages['avg_revenue_billions'] else None,
                        "Croissance CA (3 ans)": sector_averages['revenue_cagr_3yr'],
                        "P/S": sector_averages['ps'],
                        "P/FCF": sector_averages['pfcf'],
                        "ROE": None
                    }

                    comparable_data = {}
                    all_companies_for_percentile = {ticker: target_data}

                    for comp in comps:
                        try:
                            c_stock = yf.Ticker(comp)
                            c_info = c_stock.info

                            c_price = c_info.get('regularMarketPrice')
                            c_eps = c_info.get('trailingEps')
                            c_book = c_info.get('bookValue')
                            c_net_income = c_info.get('netIncomeToCommon')
                            c_revenue = c_info.get('totalRevenue')
                            c_total_equity = c_info.get('totalStockholderEquity')
                            c_revenue_cagr = calculate_revenue_cagr(comp)
                            c_fcf = calculate_fcf(comp)
                            c_market_cap = c_info.get('marketCap')

                            c_pe = c_price / c_eps if c_eps and c_eps != 0 and c_price else None
                            c_pb = c_price / c_book if c_book and c_book != 0 and c_price else None
                            c_net_margin = (c_net_income / c_revenue * 100) if c_net_income is not None and c_revenue and c_revenue != 0 else None
                            c_ps = (c_market_cap / c_revenue) if c_market_cap is not None and c_revenue and c_revenue != 0 else None
                            c_pfcf = (c_market_cap / c_fcf) if c_market_cap is not None and c_fcf and c_fcf != 0 else None
                            c_roe = (c_net_income / c_total_equity) if c_net_income is not None and c_total_equity and c_total_equity != 0 else None

                            comparable_data[comp] = {
                                "P/E": c_pe,
                                "P/B": c_pb,
                                "Marge Nette": c_net_margin,
                                "Chiffre d'Affaires Annuel": c_revenue,
                                "Croissance CA (3 ans)": c_revenue_cagr,
                                "P/S": c_ps,
                                "P/FCF": c_pfcf,
                                "ROE": c_roe
                            }
                            all_companies_for_percentile[comp] = comparable_data[comp]

                        except Exception as e:
                            st.warning(f"Erreur lors de la récupération des données pour {comp}: {e}. Ce comparable sera omis.")


                    st.markdown("### Tableau de Comparaison des Métriques Clés")
                    comparison_df = pd.DataFrame(index=all_metrics_display_order)
                    comparison_df[ticker] = [target_data.get(m) for m in all_metrics_display_order]
                    comparison_df['Moyenne Sectorielle'] = [sector_data_values.get(m) for m in all_metrics_display_order]
                    for comp in comps:
                        comparison_df[comp] = [comparable_data[comp].get(m) for m in all_metrics_display_order]

                    def format_value_for_table(value, metric_name):
                        if value is None:
                            return "N/A"
                        if metric_name in ["Marge Nette", "Croissance CA (3 ans)", "ROE"]:
                            return f"{value:.2%}"
                        elif metric_name == "Chiffre d'Affaires Annuel":
                            if value >= 1_000_000_000:
                                return f"${value / 1e9:,.2f} B"
                            elif value >= 1_000_000:
                                return f"${value / 1e6:,.2f} M"
                            else:
                                return f"${value:,.2f}"
                        else:
                            return f"{value:,.2f}"

                    st.dataframe(comparison_df.apply(lambda col: [format_value_for_table(val, idx) for idx, val in col.items()]))


                    st.markdown("### Analyse de Positionnement (Top 20% des comparables)")
                    percentile_threshold = st.slider("Seuil du top percentile à évaluer (%)", min_value=1, max_value=50, value=20) / 100

                    st.write(f"Évaluation pour **{ticker}** par rapport aux comparables et à la moyenne sectorielle :")

                    # Ratios où une valeur plus faible est meilleure
                    st.write(f"- P/E Ratio: {evaluate_top_percentile(ticker, all_companies_for_percentile, 'P/E', higher_is_better=False, percentile_target=percentile_threshold)[1]}")
                    st.write(f"- P/B Ratio: {evaluate_top_percentile(ticker, all_companies_for_percentile, 'P/B', higher_is_better=False, percentile_target=percentile_threshold)[1]}")
                    st.write(f"- P/S Ratio: {evaluate_top_percentile(ticker, all_companies_for_percentile, 'P/S', higher_is_better=False, percentile_target=percentile_threshold)[1]}")
                    st.write(f"- P/FCF Ratio: {evaluate_top_percentile(ticker, all_companies_for_percentile, 'P/FCF', higher_is_better=False, percentile_target=percentile_threshold)[1]}")

                    # Métriques où une valeur plus élevée est meilleure
                    st.write(f"- Marge Nette: {evaluate_top_percentile(ticker, all_companies_for_percentile, 'Marge Nette', higher_is_better=True, percentile_target=percentile_threshold)[1]}")
                    st.write(f"- ROE: {evaluate_top_percentile(ticker, all_companies_for_percentile, 'ROE', higher_is_better=True, percentile_target=percentile_threshold)[1]}")
                    st.write(f"- Croissance CA (3 ans): {evaluate_top_percentile(ticker, all_companies_for_percentile, 'Croissance CA (3 ans)', higher_is_better=True, percentile_target=percentile_threshold)[1]}")

                    advice = "L'analyse comparative fournit un contexte de marché crucial. Cherchez des entreprises dont les multiples sont inférieurs à la moyenne sectorielle et dont les métriques de rentabilité et de croissance sont supérieures."
                    st.info(advice)

            st.subheader("Générer un Rapport PDF")
            if st.button("Télécharger le Rapport PDF"):
                pdf_output = generate_pdf_report(
                    ticker=ticker,
                    dcf_value=dcf_value,
                    market_value=market_cap,
                    pe_ratio=pe_ratio,
                    pb_ratio=pb_ratio,
                    ev=ev,
                    roe=roe,
                    debt_equity=debt_equity,
                    advice=advice
                )
                st.download_button(
                    label="Cliquez ici pour télécharger",
                    data=pdf_output,
                    file_name=f"Rapport_Valorisation_{ticker}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf"
                )

        except Exception as e:
            st.error(f"Une erreur est survenue : {e}")
            st.info("Veuillez vérifier le ticker ou la disponibilité des données. Il est possible que Yahoo Finance n'ait pas toutes les informations pour cette entreprise.")

# Ce bloc est pour le test direct du fichier, ignoré lors de l'importation dans utilisateur.py
if __name__ == "__main__":
    st.set_page_config(layout="wide", page_title="Valorisation Grande Entreprise")
    grande_entreprise_page()