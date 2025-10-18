# startup.py (complet pour site pro)
from fpdf import FPDF
import datetime
def calculate_marge_brute(revenu, cogs):
    return revenu - cogs

def calculate_ebitda(revenu, cogs, opex):
    return revenu - cogs - opex

def calculate_npv(cash_flows, wacc, terminal_growth_rate):
    npv = 0
    for i, cf in enumerate(cash_flows):
        npv += cf / ((1 + wacc) ** (i + 1))

    terminal_value = cash_flows[-1] * (1 + terminal_growth_rate) / (wacc - terminal_growth_rate)
    npv += terminal_value / ((1 + wacc) ** len(cash_flows))
    return npv

def calculate_score_alpha(answers: list, max_score=5):
    total_questions = len(answers)
    total_score = sum(answers)
    score = (total_score / (total_questions * max_score)) * 100
    return round(score)

def calculate_alpha_premium(score):
    if score < 50:
        return 0.0
    max_premium = 0.4
    return ((score - 50) / 50) * max_premium

def apply_alpha(base_valuation, premium):
    return base_valuation * (1 + premium)

def compute_financial_valuation(inputs):
    # inputs: dict with revenues, cogs, opex, etc.
    revenu = inputs['revenu']
    cogs = inputs['cogs']
    opex = inputs['opex']
    cashflows = inputs['fcf']
    wacc = inputs['wacc']
    terminal_growth = inputs['terminal_growth']

    marge = calculate_marge_brute(revenu, cogs)
    ebitda = calculate_ebitda(revenu, cogs, opex)
    dcf_valuation = calculate_npv(cashflows, wacc, terminal_growth)

    return marge, ebitda, dcf_valuation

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
