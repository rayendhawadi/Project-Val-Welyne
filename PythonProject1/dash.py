import streamlit as st
import pandas as pd
import numpy as np
import mysql.connector
import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns
import matplotlib.pyplot as plt
from decimal import Decimal

def afficher_dashboard():
    # Connexion à MySQL
    cnx = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="user"
    )
    cursor = cnx.cursor()

    st.set_page_config(layout="wide", page_title="Dashboard Pricing")
    st.sidebar.markdown("## 🎨 Apparence")

    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = False

    st.session_state.dark_mode = st.sidebar.toggle("🌙 Activer le mode sombre", value=st.session_state.dark_mode)
    dark_mode = st.session_state.dark_mode

    # Appliquer le CSS basé sur le mode
    if dark_mode:
        background = "#1E1E1E"
        text_color = "#F8FAFC"
        card_bg = "#2D2D2D"
        shadow = "0 4px 12px rgba(0,0,0,0.5)"
        plotly_template = "plotly_dark"
    else:
        background = "#FFFFFF"
        text_color = "#1E293B"
        card_bg = "#FFFFFF"
        shadow = "0 4px 12px rgba(0,0,0,0.08)"
        plotly_template = "plotly"

    # ✅ CSS injecté avec sélecteurs Streamlit
    st.markdown(f"""
            <style>
                .stApp {{
                    background-color: {background};
                    color: {text_color};
                }}
                .metric-card {{
                    padding: 1.2rem;
                    border-radius: 12px;
                    background: {card_bg};
                    box-shadow: {shadow};
                    margin-bottom: 1rem;
                    border-left: 4px solid;
                }}
                .metric-title {{
                    font-size: 0.9rem;
                    color: #94A3B8;
                    font-weight: 600;
                    text-transform: uppercase;
                    letter-spacing: 0.5px;
                    margin-bottom: 0.5rem;
                }}
                .metric-value {{
                    font-size: 1.8rem;
                    font-weight: 700;
                    margin: 0.5rem 0;
                    color: {text_color};
                }}
                .metric-delta {{
                    font-size: 0.9rem;
                    font-weight: 600;
                    display: flex;
                    align-items: center;
                    gap: 4px;
                }}
                .positive {{
                    color: #10B981;
                }}
                .negative {{
                    color: #EF4444;
                }}
                .icon {{
                    font-size: 1.2rem;
                }}
                .conversion-card {{ border-left-color: #8B5CF6; }}
                .sales-card {{ border-left-color: #3B82F6; }}
                .revenue-card {{ border-left-color: #EC4899; }}
                .profit-card {{ border-left-color: #F59E0B; }}
            </style>
        """, unsafe_allow_html=True)

    st.markdown("<h1 style='text-align: center;'>📊 Dashboard Global - Pricing & Décision</h1>", unsafe_allow_html=True)
    st.markdown("---")

    # --- Récupérer les années disponibles ---
    cursor.execute("SELECT DISTINCT année FROM dash ORDER BY année")
    annees_disponibles = [row[0] for row in cursor.fetchall()]

    # --- Récupérer les régions disponibles ---
    cursor.execute("SELECT DISTINCT région FROM dash ORDER BY région")
    regions_disponibles = [row[0] for row in cursor.fetchall()]

    # --- Multiselect dans la sidebar ---
    st.sidebar.header("Filtres")
    annees_sel = st.sidebar.multiselect("Sélectionnez année(s)", annees_disponibles, default=annees_disponibles)
    regions_sel = st.sidebar.multiselect("Sélectionnez région(s)", regions_disponibles, default=regions_disponibles)

    # Si aucune sélection, on ne peut rien afficher
    if not annees_sel or not regions_sel:
        st.warning("Veuillez sélectionner au moins une année et une région dans les filtres.")
        cursor.close()
        cnx.close()
        return

    # ---------- KPIs ----------
    st.markdown("### 📌 Indicateurs Clés")
    col1, col2, col3, col4 = st.columns(4)

    query_kpis = f"""
        SELECT
            SUM(quantité),
            SUM(revenu_totale),
            SUM(profit),
            AVG(objectif_atteind)
        FROM dash
        WHERE année IN ({','.join(['%s']*len(annees_sel))})
          AND région IN ({','.join(['%s']*len(regions_sel))})
    """
    params_kpis = annees_sel + regions_sel
    cursor.execute(query_kpis, params_kpis)
    total_ventes, total_revenu, total_profit, taux_conversion = cursor.fetchone()
    total_ventes = total_ventes or 0
    total_revenu = total_revenu or 0
    total_profit = total_profit or 0
    taux_conversion = taux_conversion or 0

    # Style CSS personnalisé avec palette de couleurs moderne
    st.markdown("""
    <style>
        .metric-card {
            padding: 1.2rem;
            border-radius: 12px;
            background: white;
            box-shadow: 0 4px 12px rgba(0,0,0,0.08);
            margin-bottom: 1rem;
            border-left: 4px solid;
        }
        .metric-title {
            font-size: 0.9rem;
            color: #64748B;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 0.5rem;
        }
        .metric-value {
            font-size: 1.8rem;
            font-weight: 700;
            margin: 0.5rem 0;
            color: #1E293B;
        }
        .metric-delta {
            font-size: 0.9rem;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 4px;
        }
        .positive {
            color: #10B981;
        }
        .negative {
            color: #EF4444;
        }
        .icon {
            font-size: 1.2rem;
        }
        .conversion-card {
            border-left-color: #8B5CF6;
        }
        .sales-card {
            border-left-color: #3B82F6;
        }
        .revenue-card {
            border-left-color: #EC4899;
        }
        .profit-card {
            border-left-color: #F59E0B;
        }
    </style>
    """, unsafe_allow_html=True)

    # Fonction de formatage améliorée
    def format_value(value, metric_type=None):
        if metric_type == "currency":
            if value >= 1_000_000:
                return f"${value / 1_000_000:.2f}M"
            elif value >= 1_000:
                return f"${value / 1_000:.0f}K"
            return f"€{int(value):,}"
        elif metric_type == "percent":
            return f"{value:.2f}%"
        else:
            if value >= 1_000:
                return f"{value / 1_000:.0f}K"
            return f"{int(value):,}"

    # Affichage des indicateurs
    col1, col2, col3, col4 = st.columns(4)

    with col3:
        st.markdown(f"""
        <div class="metric-card conversion-card">
            <div class="metric-title">Taux de conversion</div>
            <div class="metric-value">{format_value(taux_conversion, "percent")}</div>
            <div class="metric-delta positive">
                <span class="icon">↑</span> +0.9%
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col1:
        st.markdown(f"""
        <div class="metric-card sales-card">
            <div class="metric-title">Nombre de ventes</div>
            <div class="metric-value">{format_value(total_ventes)}</div>
            <div class="metric-delta positive">
                <span class="icon">↑</span> +3.4%
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card revenue-card">
            <div class="metric-title">Revenu total</div>
            <div class="metric-value">{format_value(total_revenu, "currency")}</div>
            <div class="metric-delta positive">
                <span class="icon">↑</span> +5.1%
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        delta_class = "positive" if total_profit >= 0 else "negative"
        delta_icon = "↑" if total_profit >= 0 else "↓"
        delta_value = abs(total_profit / total_revenu * 100) if total_revenu else 0

        st.markdown(f"""
        <div class="metric-card profit-card">
            <div class="metric-title">Marge bénéficiaire</div>
            <div class="metric-value">{format_value(total_profit, "currency")}</div>
            <div class="metric-delta {delta_class}">
                <span class="icon">{delta_icon}</span> {delta_value:.1f}%
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # ---------- Revenu par mois filtré ----------
    query_mois = f"""
        SELECT mois, SUM(revenu_totale)
        FROM dash
        WHERE année IN ({','.join(['%s']*len(annees_sel))})
          AND région IN ({','.join(['%s']*len(regions_sel))})
        GROUP BY mois
        ORDER BY FIELD(mois, 'January','February','March','April','May','June','July','August','September','October','November','December')
    """
    params_mois = annees_sel + regions_sel
    cursor.execute(query_mois, params_mois)
    mois_revenu = cursor.fetchall()
    df_month = pd.DataFrame(mois_revenu, columns=["Mois", "Revenu"])

    col5, col6, col7 = st.columns([2, 2, 2])

    with col5:
        st.subheader("📅 Revenu par mois")
        if df_month.empty:
            st.write("Aucune donnée pour ces filtres.")
        else:
            fig = px.bar(
                df_month,
                x="Revenu",
                y="Mois",
                orientation='h',
                color_discrete_sequence=['#00FFFF']  # Cyan plus visible en mode sombre
            )

            # Configuration avancée pour le mode sombre
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                xaxis=dict(
                    showgrid=True,
                    gridcolor='rgba(255,255,255,0.2)' if dark_mode else 'rgba(0,0,0,0.1)',
                    linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                    tickfont=dict(color='white' if dark_mode else 'black')
                ),
                yaxis=dict(
                    showgrid=False,  # Désactive les grilles verticales pour plus de lisibilité
                    linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                    tickfont=dict(color='white' if dark_mode else 'black')
                ),
                font=dict(color='white' if dark_mode else 'black'),
                margin=dict(l=20, r=20, t=40, b=20)
            )

            # Configuration spécifique pour les barres
            fig.update_traces(
                marker_line_width=0,
                opacity=0.8
            )

            # Injection CSS supplémentaire
            st.markdown("""
            <style>
                div[data-testid="stHorizontalBlock"] > div > div > div > div > div > div.js-plotly-plot {
                    background: transparent !important;
                }
                div[data-testid="stHorizontalBlock"] > div > div > div > div > div > div.js-plotly-plot > div.plot-container.plotly > div > svg > rect {
                    fill: transparent !important;
                }
            </style>
            """, unsafe_allow_html=True)

            st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

    with col6:
        st.subheader("🎯 Objectif")

        # Création du gauge
        gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=taux_conversion,
            delta={'reference': 85},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': "#00CCCC"},  # Même cyan que dans col5 pour cohérence
                'steps': [
                    {'range': [0, 50], 'color': "#FF6B6B"},  # Rouge plus doux
                    {'range': [50, 75], 'color': "#FFD166"},  # Orange plus doux
                    {'range': [75, 100], 'color': "#06D6A0"}],  # Vert plus doux
                'threshold': {
                    'line': {'color': "white", 'width': 4},
                    'thickness': 0.75,
                    'value': taux_conversion
                }
            },
            title={
                'text': "Objectif atteint (%)",
                'font': {'color': 'white' if dark_mode else 'black'}
            },
            number={
                'font': {'color': 'white' if dark_mode else 'black'}
            }
        ))

        # Configuration du layout pour le mode sombre
        gauge.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font={
                'color': 'white' if dark_mode else 'black',
                'family': "Arial"
            },
            margin=dict(l=20, r=20, t=50, b=20)
        )

        # CSS supplémentaire pour fond transparent
        st.markdown("""
        <style>
            div[data-testid="stHorizontalBlock"] > div > div > div > div > div > div.js-plotly-plot {
                background: transparent !important;
            }
            div[data-testid="stHorizontalBlock"] > div > div > div > div > div > div.js-plotly-plot > div.plot-container.plotly > div > svg > rect {
                fill: transparent !important;
            }
        </style>
        """, unsafe_allow_html=True)

        st.plotly_chart(gauge, use_container_width=True, config={'displayModeBar': False})

    with col7:
        st.subheader("📈 Revenu par trimestre")

        # Requête SQL
        query_trimestre = f"""
            SELECT trimestre, SUM(revenu_totale)
            FROM dash
            WHERE année IN ({','.join(['%s'] * len(annees_sel))})
              AND région IN ({','.join(['%s'] * len(regions_sel))})
            GROUP BY trimestre ORDER BY trimestre
        """
        params_trimestre = annees_sel + regions_sel
        cursor.execute(query_trimestre, params_trimestre)
        trimestre_revenu = cursor.fetchall()

        if not trimestre_revenu:
            st.write("Aucune donnée pour ces filtres.")
        else:
            df_q = pd.DataFrame(trimestre_revenu, columns=["Trimestre", "Revenu"])

            # Création du graphique en aires
            fig_q = px.area(
                df_q,
                x="Trimestre",
                y="Revenu",
                color_discrete_sequence=['#A569BD'],  # Violet plus moderne
                template='plotly_dark' if dark_mode else 'plotly_white'
            )

            # Configuration avancée pour le mode sombre
            fig_q.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                xaxis=dict(
                    showgrid=False,
                    linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                    tickfont=dict(color='white' if dark_mode else 'black')
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor='rgba(255,255,255,0.2)' if dark_mode else 'rgba(0,0,0,0.1)',
                    linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                    tickfont=dict(color='white' if dark_mode else 'black')
                ),
                font=dict(color='white' if dark_mode else 'black'),
                margin=dict(l=20, r=20, t=40, b=20),
                hovermode='x unified'
            )

            # Personnalisation de l'aire
            fig_q.update_traces(
                line=dict(width=2.5, color='#BB8FCE'),  # Ligne plus épaisse
                fillcolor='rgba(165, 105, 189, 0.4)',  # Remplissage semi-transparent
                hovertemplate='Trimestre %{x}<br>Revenu: %{y:,.0f}€<extra></extra>'
            )

            # CSS pour fond transparent (identique aux autres colonnes)
            st.markdown("""
            <style>
                div[data-testid="stHorizontalBlock"] > div > div > div > div > div > div.js-plotly-plot {
                    background: transparent !important;
                }
                div[data-testid="stHorizontalBlock"] > div > div > div > div > div > div.js-plotly-plot > div.plot-container.plotly > div > svg > rect {
                    fill: transparent !important;
                }
            </style>
            """, unsafe_allow_html=True)

            st.plotly_chart(fig_q, use_container_width=True, config={'displayModeBar': False})

    # ---------- Graphiques catégoriels filtrés ----------
    col8, col9, col10 = st.columns([2, 2, 2])

    with col8:
        st.subheader("📊 Part des ventes par sous-catégorie")

        # Requête SQL
        query_sous_cat = f"""
            SELECT sous_catégorie, SUM(quantité)
            FROM dash
            WHERE année IN ({','.join(['%s'] * len(annees_sel))})
              AND région IN ({','.join(['%s'] * len(regions_sel))})
            GROUP BY sous_catégorie
            ORDER BY SUM(quantité) DESC
        """
        params_sous_cat = annees_sel + regions_sel
        cursor.execute(query_sous_cat, params_sous_cat)
        data_sous_cat = cursor.fetchall()

        if not data_sous_cat:
            st.write("Aucune donnée pour ces filtres.")
        else:
            labels = [row[0] for row in data_sous_cat]
            values = [row[1] for row in data_sous_cat]

            # Palette de couleurs optimisée pour le mode sombre
            colors = px.colors.qualitative.Pastel if dark_mode else px.colors.qualitative.Vivid

            # Création du camembert
            fig_pie = px.pie(
                values=values,
                names=labels,
                hole=0.3,
                color_discrete_sequence=colors,
                template='plotly_dark' if dark_mode else 'plotly_white'
            )

            # Configuration avancée
            fig_pie.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white' if dark_mode else 'black'),
                margin=dict(l=20, r=20, t=40, b=20),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.2,
                    xanchor="center",
                    x=0.5,
                    font=dict(size=10)
                ),
                hoverlabel=dict(
                    bgcolor='rgba(11, 6, 81, 0.8)' if dark_mode else 'rgba(255, 255, 255, 0.8)',
                    font_size=12,
                    font_color='white' if dark_mode else 'black'
                )
            )

            # Personnalisation des traces
            fig_pie.update_traces(
                textposition='inside',
                textinfo='percent+label',
                texttemplate='%{label}<br>%{percent:.1%}',
                marker=dict(line=dict(color='rgba(0,0,0,0.2)', width=0.5)),
                hovertemplate='<b>%{label}</b><br>Part: %{percent:.1%}<br>Quantité: %{value}<extra></extra>'
            )

            # CSS pour fond transparent
            st.markdown("""
            <style>
                div[data-testid="stHorizontalBlock"] > div > div > div > div > div > div.js-plotly-plot {
                    background: transparent !important;
                }
                div[data-testid="stHorizontalBlock"] > div > div > div > div > div > div.js-plotly-plot > div.plot-container.plotly > div > svg > rect {
                    fill: transparent !important;
                }
            </style>
            """, unsafe_allow_html=True)

            st.plotly_chart(fig_pie, use_container_width=True, config={'displayModeBar': False})

    with col9:
        st.subheader("📦 Ventes par catégorie")

        # Requête SQL
        query_cat = f"""
            SELECT catégorie, SUM(quantité*prix_unitaire)
            FROM dash
            WHERE année IN ({','.join(['%s'] * len(annees_sel))})
              AND région IN ({','.join(['%s'] * len(regions_sel))})
            GROUP BY catégorie ORDER BY catégorie
        """
        params_cat = annees_sel + regions_sel
        cursor.execute(query_cat, params_cat)
        data_cat = cursor.fetchall()

        if not data_cat:
            st.write("Aucune donnée pour ces filtres.")
        else:
            df_cat = pd.DataFrame(data_cat, columns=["Catégorie", "Ventes"])

            # Palette de couleurs adaptative
            colors = px.colors.qualitative.Pastel if dark_mode else px.colors.qualitative.Vivid

            # Création du graphique à barres
            fig_cat = px.bar(
                df_cat,
                x="Catégorie",
                y="Ventes",
                color="Catégorie",
                color_discrete_sequence=colors,
                text='Ventes',
                template='plotly_dark' if dark_mode else 'plotly_white'
            )

            # Configuration avancée
            fig_cat.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                xaxis=dict(
                    showgrid=False,
                    linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                    tickfont=dict(color='white' if dark_mode else 'black'),
                    title=None
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor='rgba(255,255,255,0.2)' if dark_mode else 'rgba(0,0,0,0.1)',
                    linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                    tickfont=dict(color='white' if dark_mode else 'black'),
                    title=None
                ),
                font=dict(color='white' if dark_mode else 'black'),
                margin=dict(l=20, r=20, t=40, b=20),
                hovermode='x unified',
                showlegend=False  # Les étiquettes sur l'axe X suffisent
            )

            # Personnalisation des barres
            fig_cat.update_traces(
                marker_line_width=0.5,
                marker_line_color='rgba(0,0,0,0.3)' if not dark_mode else 'rgba(255,255,255,0.3)',
                opacity=0.9,
                texttemplate='%{y:,.0f}€',
                textposition='outside',
                textfont_size=12,
                hovertemplate='<b>%{x}</b><br>Ventes: %{y:,.0f}€<extra></extra>'
            )

            # CSS pour fond transparent
            st.markdown("""
            <style>
                div[data-testid="stHorizontalBlock"] > div > div > div > div > div > div.js-plotly-plot {
                    background: transparent !important;
                }
                div[data-testid="stHorizontalBlock"] > div > div > div > div > div > div.js-plotly-plot > div.plot-container.plotly > div > svg > rect {
                    fill: transparent !important;
                }
            </style>
            """, unsafe_allow_html=True)

            st.plotly_chart(fig_cat, use_container_width=True, config={'displayModeBar': False})

    with col10:
        st.subheader("🧑‍🤝‍🧑 Ventes par segment")

        # Requête SQL
        query_seg = f"""
            SELECT segment, SUM(quantité*prix_unitaire)
            FROM dash
            WHERE année IN ({','.join(['%s'] * len(annees_sel))})
              AND région IN ({','.join(['%s'] * len(regions_sel))})
            GROUP BY segment ORDER BY segment
        """
        params_seg = annees_sel + regions_sel
        cursor.execute(query_seg, params_seg)
        data_seg = cursor.fetchall()

        if not data_seg:
            st.write("Aucune donnée pour ces filtres.")
        else:
            # Préparation des données
            df_seg = pd.DataFrame(data_seg, columns=["Segment", "Ventes"])

            # Palette de couleurs adaptative
            colors = px.colors.qualitative.Antique if dark_mode else px.colors.qualitative.Bold

            # Création du graphique
            fig_seg = px.bar(
                df_seg,
                x="Segment",
                y="Ventes",
                color="Segment",
                color_discrete_sequence=colors,
                text="Ventes",
                template='plotly_dark' if dark_mode else 'plotly_white'
            )

            # Configuration avancée
            fig_seg.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                xaxis=dict(
                    showgrid=False,
                    linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                    tickfont=dict(color='white' if dark_mode else 'black'),
                    title=None
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor='rgba(255,255,255,0.2)' if dark_mode else 'rgba(0,0,0,0.1)',
                    linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                    tickfont=dict(color='white' if dark_mode else 'black'),
                    title=None
                ),
                font=dict(color='white' if dark_mode else 'black'),
                margin=dict(l=20, r=20, t=40, b=20),
                hovermode='x unified',
                showlegend=False,
                uniformtext_minsize=8,
                uniformtext_mode='hide'
            )

            # Personnalisation des barres
            fig_seg.update_traces(
                marker_line_width=0.5,
                marker_line_color='rgba(255,255,255,0.5)' if dark_mode else 'rgba(0,0,0,0.3)',
                opacity=0.85,
                texttemplate='%{y:,.0f}€',
                textposition='outside',
                hovertemplate='<b>%{x}</b><br>Ventes: %{y:,.0f}€<extra></extra>'
            )

            # CSS pour fond transparent
            st.markdown("""
            <style>
                div[data-testid="stHorizontalBlock"] > div > div > div > div > div > div.js-plotly-plot {
                    background: transparent !important;
                }
                div[data-testid="stHorizontalBlock"] > div > div > div > div > div > div.js-plotly-plot > div.plot-container.plotly > div > svg > rect {
                    fill: transparent !important;
                }
            </style>
            """, unsafe_allow_html=True)

            st.plotly_chart(fig_seg, use_container_width=True, config={'displayModeBar': False})

    # ---------- Villes et Régions filtrés ----------
    col11, col12 = st.columns([2, 3])

    with col11:
        st.subheader("🏙️ Classement des villes")

        # Requête SQL
        query_villes = f"""
            SELECT ville, SUM(revenu_totale)
            FROM dash
            WHERE année IN ({','.join(['%s'] * len(annees_sel))})
              AND région IN ({','.join(['%s'] * len(regions_sel))})
            GROUP BY ville ORDER BY SUM(revenu_totale) DESC LIMIT 5
        """
        params_villes = annees_sel + regions_sel
        cursor.execute(query_villes, params_villes)
        villes_ventes = cursor.fetchall()

        if not villes_ventes:
            st.write("Aucune donnée pour ces filtres.")
        else:
            # Préparation des données
            df_villes = pd.DataFrame(villes_ventes, columns=["Ville", "Revenu"])

            # Palette de couleurs adaptative
            colors = px.colors.sequential.Mint if dark_mode else px.colors.sequential.Tealgrn

            # Création du graphique horizontal
            fig_city = px.bar(
                df_villes,
                x="Revenu",
                y="Ville",
                orientation='h',
                color="Revenu",
                color_continuous_scale=colors,
                text="Revenu",
                template='plotly_dark' if dark_mode else 'plotly_white'
            )

            # Configuration avancée
            fig_city.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                xaxis=dict(
                    showgrid=True,
                    gridcolor='rgba(255,255,255,0.2)' if dark_mode else 'rgba(0,0,0,0.1)',
                    linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                    tickfont=dict(color='white' if dark_mode else 'black'),
                    title=None
                ),
                yaxis=dict(
                    showgrid=False,
                    linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                    tickfont=dict(color='white' if dark_mode else 'black'),
                    title=None,
                    categoryorder='total ascending'  # Tri du plus grand au plus petit
                ),
                font=dict(color='white' if dark_mode else 'black'),
                margin=dict(l=20, r=20, t=40, b=20),
                hovermode='y unified',
                showlegend=False,
                coloraxis_showscale=False  # Masquer l'échelle de couleur
            )

            # Personnalisation des barres
            fig_city.update_traces(
                marker_line_width=0,
                opacity=0.9,
                texttemplate='%{x:,.0f}€',
                textposition='outside',
                textfont_size=12,
                hovertemplate='<b>%{y}</b><br>Revenu: %{x:,.0f}€<extra></extra>'
            )

            # CSS pour fond transparent
            st.markdown("""
            <style>
                div[data-testid="stHorizontalBlock"] > div > div > div > div > div > div.js-plotly-plot {
                    background: transparent !important;
                }
                div[data-testid="stHorizontalBlock"] > div > div > div > div > div > div.js-plotly-plot > div.plot-container.plotly > div > svg > rect {
                    fill: transparent !important;
                }
            </style>
            """, unsafe_allow_html=True)

            st.plotly_chart(fig_city, use_container_width=True, config={'displayModeBar': False})

    with col12:
        st.subheader("🌍 Revenu par région")

        # Requête SQL pivot
        query_region = f"""
            SELECT année,
                SUM(CASE WHEN région='Central' THEN revenu_totale ELSE 0 END) AS Central,
                SUM(CASE WHEN région='East' THEN revenu_totale ELSE 0 END) AS East,
                SUM(CASE WHEN région='South' THEN revenu_totale ELSE 0 END) AS South,
                SUM(CASE WHEN région='West' THEN revenu_totale ELSE 0 END) AS West
            FROM dash
            WHERE année IN ({','.join(['%s'] * len(annees_sel))})
              AND région IN ({','.join(['%s'] * len(regions_sel))})
            GROUP BY année
            ORDER BY année
        """
        params_region = annees_sel + regions_sel
        cursor.execute(query_region, params_region)
        region_data = cursor.fetchall()

        if not region_data:
            st.write("Aucune donnée pour ces filtres.")
        else:
            df_region = pd.DataFrame(region_data, columns=["Année", "Central", "East", "South", "West"])

            # Transformation des données pour avoir le format attendu
            df_melted = df_region.melt(id_vars="Année", var_name="Région", value_name="Revenu")

            # Palette de couleurs adaptée
            colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']  # Couleurs distinctes

            # Création du graphique avec orientation verticale
            fig_region = px.bar(
                df_melted,
                x="Région",
                y="Revenu",
                color="Région",
                facet_col="Année",
                facet_col_wrap=min(4, len(annees_sel)),  # Maximum 4 colonnes par ligne
                color_discrete_sequence=colors,
                template='plotly_dark' if dark_mode else 'plotly_white'
            )

            # Configuration avancée
            fig_region.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                xaxis=dict(
                    showgrid=False,
                    linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                    tickfont=dict(color='white' if dark_mode else 'black'),
                    title=None
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor='rgba(255,255,255,0.2)' if dark_mode else 'rgba(0,0,0,0.1)',
                    linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                    tickfont=dict(color='white' if dark_mode else 'black'),
                    title=None
                ),
                font=dict(color='white' if dark_mode else 'black'),
                margin=dict(l=20, r=20, t=40, b=20),
                hovermode='x unified',
                showlegend=False  # On masque la légende car les labels sont déjà sur l'axe X
            )

            # Personnalisation des barres
            fig_region.update_traces(
                marker_line_width=0.5,
                marker_line_color='rgba(255,255,255,0.5)' if dark_mode else 'rgba(0,0,0,0.2)',
                opacity=0.9,
                hovertemplate='<b>%{x}</b><br>Année: %{parentSubplotName}<br>Revenu: %{y:,.0f}€<extra></extra>'
            )

            # Configuration des facettes
            fig_region.update_annotations(
                font=dict(size=12, color='white' if dark_mode else 'black')
            )

            # CSS pour fond transparent
            st.markdown("""
            <style>
                div[data-testid="stHorizontalBlock"] > div > div > div > div > div > div.js-plotly-plot {
                    background: transparent !important;
                }
                div[data-testid="stHorizontalBlock"] > div > div > div > div > div > div.js-plotly-plot > div.plot-container.plotly > div > svg > rect {
                    fill: transparent !important;
                }
            </style>
            """, unsafe_allow_html=True)

            st.plotly_chart(fig_region, use_container_width=True, config={'displayModeBar': False})

    # ---------- Salaires & Profits filtrés ----------
    st.markdown("---")
    col13, col14 = st.columns(2)

    with col13:
        st.subheader("💼 Salaires moyens par région")

        # Requête SQL optimisée
        query_salaires = f"""
            SELECT région, 
                   ROUND(AVG(salaire_moyen), 2) AS salaire_moyen_arrondi
            FROM dash
            WHERE année IN ({','.join(['%s'] * len(annees_sel))})
              AND région IN ({','.join(['%s'] * len(regions_sel))})
            GROUP BY région
            ORDER BY salaire_moyen_arrondi DESC
        """
        params_salaires = annees_sel + regions_sel

        try:
            cursor.execute(query_salaires, params_salaires)
            salaires = cursor.fetchall()

            if not salaires:
                st.info("Aucune donnée disponible pour les filtres sélectionnés.")
            else:
                df_sal = pd.DataFrame(salaires, columns=["Région", "Salaire Moyen"])

                # Palette de couleurs cohérente avec le premier graphique
                colors = px.colors.qualitative.Plotly[:len(df_sal)]

                # Création du graphique avec style similaire
                fig_sal = px.bar(
                    df_sal,
                    x="Région",
                    y="Salaire Moyen",
                    color="Région",
                    color_discrete_sequence=colors,
                    text="Salaire Moyen",
                    template='plotly_dark' if dark_mode else 'plotly_white'
                )

                # Personnalisation avancée
                fig_sal.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    xaxis=dict(
                        showgrid=False,
                        linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                        tickfont=dict(color='white' if dark_mode else 'black'),
                        title=None,
                        categoryorder='total descending'
                    ),
                    yaxis=dict(
                        showgrid=True,
                        gridcolor='rgba(255,255,255,0.2)' if dark_mode else 'rgba(0,0,0,0.1)',
                        linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                        tickfont=dict(color='white' if dark_mode else 'black'),
                        title=None
                    ),
                    font=dict(color='white' if dark_mode else 'black'),
                    margin=dict(l=20, r=20, t=40, b=20),
                    showlegend=False,
                    hovermode='x unified'
                )

                # Personnalisation des barres
                fig_sal.update_traces(
                    marker_line_width=0.5,
                    marker_line_color='rgba(255,255,255,0.5)' if dark_mode else 'rgba(0,0,0,0.2)',
                    opacity=0.9,
                    texttemplate='%{y:,.2f} €',
                    textposition='outside',
                    textfont_size=10,
                    hovertemplate='<b>%{x}</b><br>Salaire Moyen: %{y:,.2f} €<extra></extra>'
                )

                # Affichage du graphique
                st.plotly_chart(
                    fig_sal,
                    use_container_width=True,
                    config={
                        'displayModeBar': True,
                        'displaylogo': False,
                        'modeBarButtonsToRemove': ['lasso2d', 'select2d']
                    }
                )

        except Exception as e:
            st.error(f"Erreur lors de la récupération des données: {str(e)}")
    with col14:
        st.subheader("💰 Profits totaux par région")

        # Requête SQL optimisée avec formatage numérique
        query_profits = f"""
            SELECT région, 
                   ROUND(SUM(profit), 2) AS profit_arrondi
            FROM dash
            WHERE année IN ({','.join(['%s'] * len(annees_sel))})
              AND région IN ({','.join(['%s'] * len(regions_sel))})
            GROUP BY région
            ORDER BY profit_arrondi DESC
        """
        params_profits = annees_sel + regions_sel

        try:
            cursor.execute(query_profits, params_profits)
            profits = cursor.fetchall()

            if not profits:
                st.info("Aucun profit enregistré pour les critères sélectionnés.")
            else:
                df_profit = pd.DataFrame(profits, columns=["Région", "Profit Total"])

                # Palette de couleurs synchronisée avec les autres graphiques
                region_order = ["Central", "East", "South", "West"]
                colors = px.colors.qualitative.Plotly[:4]  # 4 couleurs comme les autres graphiques

                # Création du graphique à barres
                fig_profit = px.bar(
                    df_profit,
                    x="Région",
                    y="Profit Total",
                    color="Région",
                    color_discrete_sequence=colors,
                    category_orders={"Région": region_order},
                    text="Profit Total",
                    template='plotly_dark' if dark_mode else 'plotly_white'
                )

                # Configuration avancée du layout
                fig_profit.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    xaxis=dict(
                        showgrid=False,
                        linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                        tickfont=dict(color='white' if dark_mode else 'black'),
                        title=None,
                        type='category'
                    ),
                    yaxis=dict(
                        showgrid=True,
                        gridcolor='rgba(255,255,255,0.2)' if dark_mode else 'rgba(0,0,0,0.1)',
                        linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                        tickfont=dict(color='white' if dark_mode else 'black'),
                        title=None,
                        tickprefix="€ ",
                        ticksuffix=" ",
                        separatethousands=True
                    ),
                    font=dict(color='white' if dark_mode else 'black'),
                    margin=dict(l=20, r=20, t=40, b=20),
                    hovermode='x unified',
                    showlegend=False,
                    uniformtext_minsize=8
                )

                # Personnalisation des barres
                fig_profit.update_traces(
                    marker_line_width=0.5,
                    marker_line_color='rgba(255,255,255,0.5)' if dark_mode else 'rgba(0,0,0,0.2)',
                    opacity=0.9,
                    texttemplate='%{y:,.2f} €',
                    textposition='outside',
                    textfont_size=10,
                    hovertemplate='<b>%{x}</b><br>Profit Total: %{y:,.2f} €<extra></extra>'
                )

                # Ajout d'une ligne horizontale à zéro pour référence
                fig_profit.add_hline(
                    y=0,
                    line_width=1,
                    line_dash="dot",
                    line_color='white' if dark_mode else 'gray'
                )

                # Affichage responsive
                st.plotly_chart(
                    fig_profit,
                    use_container_width=True,
                    config={
                        'displayModeBar': True,
                        'displaylogo': False,
                        'modeBarButtonsToRemove': ['lasso2d', 'select2d'],
                        'locale': 'fr'
                    }
                )

        except Exception as e:
            st.error(f"Erreur lors du calcul des profits: {str(e)}")
    col15, col16 = st.columns(2)

    with col15:
        st.subheader("🏆 Top 5 Produits")

        # Requête SQL corrigée et simplifiée
        query_top_produits = f"""
            WITH total_ventes AS (
                SELECT SUM(quantité) as total 
                FROM dash 
                WHERE année IN ({','.join(['%s'] * len(annees_sel))})
                  AND région IN ({','.join(['%s'] * len(regions_sel))})
            )
            SELECT 
                produit, 
                SUM(quantité) as total_ventes,
                ROUND(SUM(quantité) * 100.0 / (SELECT total FROM total_ventes), 1) as part_marche
            FROM dash
            WHERE année IN ({','.join(['%s'] * len(annees_sel))})
              AND région IN ({','.join(['%s'] * len(regions_sel))})
            GROUP BY produit
            ORDER BY total_ventes DESC
            LIMIT 5
        """
        params_top_produits = annees_sel + regions_sel + annees_sel + regions_sel

        try:
            cursor.execute(query_top_produits, params_top_produits)
            top_produits = cursor.fetchall()

            if not top_produits:
                st.info("Aucune donnée de vente pour les filtres sélectionnés.")
            else:
                df_top_produits = pd.DataFrame(top_produits,
                                               columns=["Produit", "Quantité vendue", "Part de marché (%)"])

                # Palette de couleurs dynamique
                colors = px.colors.sequential.Viridis[:len(df_top_produits)]

                # Création du graphique horizontal
                fig_top_produits = px.bar(
                    df_top_produits,
                    y="Produit",
                    x="Quantité vendue",
                    color="Produit",
                    orientation='h',
                    color_discrete_sequence=colors,
                    text="Quantité vendue",
                    template='plotly_dark' if dark_mode else 'plotly_white',
                    hover_data={"Part de marché (%)": True}
                )

                # Configuration avancée
                fig_top_produits.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    yaxis=dict(
                        title=None,
                        showgrid=False,
                        linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                        tickfont=dict(color='white' if dark_mode else 'black'),
                        categoryorder='total ascending'
                    ),
                    xaxis=dict(
                        title=None,
                        showgrid=True,
                        gridcolor='rgba(255,255,255,0.2)' if dark_mode else 'rgba(0,0,0,0.1)',
                        linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                        tickfont=dict(color='white' if dark_mode else 'black'),
                        separatethousands=True
                    ),
                    font=dict(color='white' if dark_mode else 'black'),
                    margin=dict(l=20, r=20, t=40, b=20),
                    showlegend=False,
                    hovermode='y unified',
                    height=400
                )

                # Personnalisation des barres
                fig_top_produits.update_traces(
                    marker_line_width=0.5,
                    marker_line_color='rgba(255,255,255,0.5)' if dark_mode else 'rgba(0,0,0,0.2)',
                    opacity=0.9,
                    texttemplate='%{x:,.0f}',
                    textposition='outside',
                    textfont_size=10,
                    hovertemplate='<b>%{y}</b><br>Ventes: %{x:,.0f} unités<br>Part de marché: %{customdata[0][0]:.1f}%<extra></extra>'
                )

                st.plotly_chart(
                    fig_top_produits,
                    use_container_width=True,
                    config={
                        'displayModeBar': True,
                        'displaylogo': False,
                        'modeBarButtonsToRemove': ['lasso2d', 'select2d'],
                        'locale': 'fr'
                    }
                )

        except Exception as e:
            st.error(f"Erreur lors de l'analyse des produits: {str(e)}")

    with col16:
        st.subheader("📂 Top 5 Catégories")

        # Requête SQL optimisée avec calcul de part de marché
        query_top_categories = f"""
            WITH ventes_totales AS (
                SELECT SUM(quantité) as total 
                FROM dash 
                WHERE année IN ({','.join(['%s'] * len(annees_sel))})
                  AND région IN ({','.join(['%s'] * len(regions_sel))})
            )
            SELECT 
                catégorie, 
                SUM(quantité) as total_ventes,
                ROUND(SUM(quantité) * 100.0 / (SELECT total FROM ventes_totales), 1) as part_marche
            FROM dash
            WHERE année IN ({','.join(['%s'] * len(annees_sel))})
              AND région IN ({','.join(['%s'] * len(regions_sel))})
            GROUP BY catégorie
            ORDER BY total_ventes DESC
            LIMIT 5
        """
        params_top_categories = annees_sel + regions_sel + annees_sel + regions_sel

        try:
            cursor.execute(query_top_categories, params_top_categories)
            top_categories = cursor.fetchall()

            if not top_categories:
                st.info("Aucune donnée de vente pour les filtres sélectionnés.")
            else:
                df_top_categories = pd.DataFrame(top_categories,
                                                 columns=["Catégorie", "Quantité vendue", "Part de marché (%)"])

                # Palette de couleurs adaptative
                colors = px.colors.sequential.Plasma[:len(df_top_categories)]

                # Création du graphique horizontal
                fig_top_categories = px.bar(
                    df_top_categories,
                    y="Catégorie",
                    x="Quantité vendue",
                    color="Catégorie",
                    orientation='h',
                    color_discrete_sequence=colors,
                    text="Part de marché (%)",
                    template='plotly_dark' if dark_mode else 'plotly_white',
                    hover_data={"Quantité vendue": True, "Part de marché (%)": True}
                )

                # Configuration avancée du layout
                fig_top_categories.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    yaxis=dict(
                        title=None,
                        showgrid=False,
                        linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                        tickfont=dict(color='white' if dark_mode else 'black'),
                        categoryorder='total ascending'
                    ),
                    xaxis=dict(
                        title=None,
                        showgrid=True,
                        gridcolor='rgba(255,255,255,0.2)' if dark_mode else 'rgba(0,0,0,0.1)',
                        linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                        tickfont=dict(color='white' if dark_mode else 'black'),
                        separatethousands=True
                    ),
                    font=dict(color='white' if dark_mode else 'black'),
                    margin=dict(l=20, r=20, t=40, b=20),
                    showlegend=False,
                    hovermode='y unified',
                    height=400
                )

                # Personnalisation des barres
                fig_top_categories.update_traces(
                    marker_line_width=0.5,
                    marker_line_color='rgba(255,255,255,0.5)' if dark_mode else 'rgba(0,0,0,0.2)',
                    opacity=0.9,
                    texttemplate='%{x:,.0f}',
                    textposition='outside',
                    textfont_size=10,
                    hovertemplate='<b>%{y}</b><br>Ventes: %{x:,.0f} unités<br>Part de marché: %{customdata[0][0]:.1f}%<extra></extra>'
                )

                # Ajout d'une annotation pour le total
                total_ventes = df_top_categories["Quantité vendue"].sum()
                fig_top_categories.add_annotation(
                    x=0.95,
                    y=0.05,
                    xref='paper',
                    yref='paper',
                    text=f"Total: {total_ventes:,.0f} unités",
                    showarrow=False,
                    font=dict(size=10),
                    bgcolor='rgba(255,255,255,0.2)' if dark_mode else 'rgba(0,0,0,0.1)',
                    bordercolor='rgba(255,255,255,0.5)' if dark_mode else 'rgba(0,0,0,0.2)'
                )

                # Affichage responsive
                st.plotly_chart(
                    fig_top_categories,
                    use_container_width=True,
                    config={
                        'displayModeBar': True,
                        'displaylogo': False,
                        'modeBarButtonsToRemove': ['lasso2d', 'select2d'],
                        'locale': 'fr'
                    }
                )

        except Exception as e:
            st.error(f"Erreur lors de l'analyse des catégories: {str(e)}")

    st.subheader("📊 Évolution Cumulée des Revenus vs Objectif")

    # Requête optimisée avec ordre chronologique des mois
    query_cumul = f"""
        SELECT 
            mois, 
            SUM(revenu_totale) AS revenu_mensuel
        FROM dash
        WHERE année IN ({','.join(['%s'] * len(annees_sel))})
          AND région IN ({','.join(['%s'] * len(regions_sel))})
        GROUP BY mois, 
                 FIELD(mois, 'Janvier','Février','Mars','Avril','Mai','Juin',
                             'Juillet','Août','Septembre','Octobre','Novembre','Décembre')
        ORDER BY FIELD(mois, 'Janvier','Février','Mars','Avril','Mai','Juin',
                             'Juillet','Août','Septembre','Octobre','Novembre','Décembre')
    """
    params_cumul = annees_sel + regions_sel

    try:
        cursor.execute(query_cumul, params_cumul)
        cumul_data = cursor.fetchall()

        if not cumul_data:
            st.warning("Aucune donnée disponible pour le cumul des revenus.")
        else:
            df_cumul = pd.DataFrame(cumul_data, columns=["Mois", "Revenu"])
            df_cumul["Cumul Revenu"] = df_cumul["Revenu"].cumsum()

            # Saisie utilisateur avec valeur par défaut intelligente
            default_objectif = int(df_cumul["Revenu"].mean() * 1.2)  # 20% au-dessus de la moyenne
            objectif_mensuel = st.number_input(
                "🎯 Objectif mensuel (€)",
                min_value=0,
                step=1000,
                value=default_objectif,
                format="%d"
            )

            # Calcul des cumuls
            df_cumul["Cumul Objectif"] = objectif_mensuel * (df_cumul.index + 1)
            df_cumul["Écart"] = df_cumul["Cumul Revenu"] - df_cumul["Cumul Objectif"]

            # Création du graphique avec style cohérent
            fig_cumul = go.Figure()

            # Revenu cumulé
            fig_cumul.add_trace(go.Scatter(
                x=df_cumul["Mois"],
                y=df_cumul["Cumul Revenu"],
                mode='lines+markers+text',
                name="Revenu Cumulé",
                line=dict(color='#4ECDC4', width=3),
                marker=dict(size=8),
                text=df_cumul["Cumul Revenu"].apply(lambda x: f"{x:,.0f}€"),
                textposition="top center",
                hovertemplate="<b>%{x}</b><br>Revenu Cumulé: %{y:,.0f}€<extra></extra>"
            ))

            # Objectif cumulé
            fig_cumul.add_trace(go.Scatter(
                x=df_cumul["Mois"],
                y=df_cumul["Cumul Objectif"],
                mode='lines+markers',
                name="Objectif Cumulé",
                line=dict(color='#FF6B6B', width=3, dash='dot'),
                marker=dict(symbol='diamond', size=8),
                hovertemplate="<b>%{x}</b><br>Objectif: %{y:,.0f}€<extra></extra>"
            ))

            # Zone colorée pour l'écart
            fig_cumul.add_trace(go.Scatter(
                x=df_cumul["Mois"].tolist() + df_cumul["Mois"].tolist()[::-1],
                y=(df_cumul["Cumul Revenu"].tolist() + df_cumul["Cumul Objectif"].tolist()[::-1]),
                fill='toself',
                fillcolor='rgba(78, 205, 196, 0.2)',
                line=dict(color='rgba(255,255,255,0)'),
                hoverinfo="skip",
                showlegend=False
            ))

            # Mise en forme avancée
            fig_cumul.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                xaxis=dict(
                    showgrid=False,
                    linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                    tickfont=dict(color='white' if dark_mode else 'black'),
                    title=None
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor='rgba(255,255,255,0.2)' if dark_mode else 'rgba(0,0,0,0.1)',
                    linecolor='rgba(255,255,255,0.8)' if dark_mode else 'rgba(0,0,0,0.8)',
                    tickfont=dict(color='white' if dark_mode else 'black'),
                    title=None,
                    tickprefix="€ ",
                    separatethousands=True
                ),
                font=dict(color='white' if dark_mode else 'black'),
                margin=dict(l=20, r=20, t=40, b=20),
                hovermode='x unified',
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.3,
                    xanchor="center",
                    x=0.5
                ),
                height=500
            )

            # Affichage des KPI
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Revenu Total", f"{df_cumul['Cumul Revenu'].iloc[-1]:,.0f}€")
            with col2:
                ecart = df_cumul['Écart'].iloc[-1]
                st.metric(
                    "Écart vs Objectif",
                    f"{abs(ecart):,.0f}€",
                    f"{'Supérieur' if ecart > 0 else 'Inférieur'} de" if ecart != 0 else "Atteint",
                    delta_color="normal"
                )

            st.plotly_chart(fig_cumul, use_container_width=True, config={'displayModeBar': False})

    except Exception as e:
        st.error(f"Erreur lors du calcul du cumul: {str(e)}")
    st.subheader("🌍 Carte géographique des performances par ville")

    query = f"""
        SELECT ville, SUM(revenu_totale) AS revenu, AVG(latitude) as lat, AVG(longitude) as lon
        FROM dash
        WHERE année IN ({','.join(['%s'] * len(annees_sel))})
          AND région IN ({','.join(['%s'] * len(regions_sel))})
          AND latitude IS NOT NULL 
          AND longitude IS NOT NULL
          AND latitude BETWEEN -90 AND 90
          AND longitude BETWEEN -180 AND 180
        GROUP BY ville
    """
    params = annees_sel + regions_sel
    cursor.execute(query, params)
    data = cursor.fetchall()

    if data:
        df = pd.DataFrame(data, columns=["Ville", "Revenu", "Latitude", "Longitude"])

        # Conversion explicite en float et numpy array
        df["Latitude"] = df["Latitude"].astype(float)
        df["Longitude"] = df["Longitude"].astype(float)
        df["Revenu"] = df["Revenu"].astype(float)

        # Normalisation des revenus pour la taille des bulles
        min_revenu = df["Revenu"].min()
        max_revenu = df["Revenu"].max()
        df["Taille_bulle"] = (df["Revenu"] - min_revenu) / (max_revenu - min_revenu) * 30 + 5

        # Création de la carte avec des types natifs Python
        fig = px.scatter_mapbox(
            df,
            lat="Latitude",
            lon="Longitude",
            size="Taille_bulle",
            hover_name="Ville",
            hover_data={"Revenu": ":,.2f", "Taille_bulle": False},
            color="Revenu",
            color_continuous_scale=px.colors.cyclical.IceFire,
            size_max=30,
            zoom=4,
            height=600
        )
        fig.update_layout(
            mapbox_style="open-street-map",
            margin={"r": 0, "t": 30, "l": 0, "b": 0},
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("Aucune donnée géolocalisée disponible pour ces filtres.")

    cursor.close()
    cnx.close()