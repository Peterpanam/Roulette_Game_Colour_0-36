# -*- coding: utf-8 -*-
"""
Created on Sun Nov 16 15:28:09 2025

@author: pierr
"""


# -*- coding: utf-8 -*-
"""
Fixed version with:
- Historique à droite
- Police plus grande pour l'historique
- Correction de l'erreur TypeError
"""

import streamlit as st
import random
import pandas as pd

st.set_page_config(page_title="🎲 Roulette interactive", page_icon="🎰", layout="wide")

# --- Style CSS pour modifier l'apparence des boutons ---
st.markdown("""
    <style>
        /* Taille et police du texte dans les boutons */
        .stButton > button {
            font-size: 28px !important;   /* taille du texte */
            font-weight: 700!important; /* gras */
            padding: 20px 30px !important; /* espace intérieur */ }

        /* Optionnel : arrondir les boutons */
        .stButton > button { border-radius: 14px !important;}
    </style>
""", unsafe_allow_html=True)


st.title("🎰 Jeu de roulette - Rouge (R) ou Noir (N)")
st.write("Mise sur l’issue du prochain tirage et regarde ton gain évoluer 💰")

# === Initialisation ===
if "historique" not in st.session_state:
    st.session_state.historique = []
if "paris" not in st.session_state:
    st.session_state.paris = []
if "mises" not in st.session_state:
    st.session_state.mises = []
if "gains" not in st.session_state:
    st.session_state.gains = []
if "gain_total" not in st.session_state:
    st.session_state.gain_total = 0.0

M = 10
mise_min = 0.0

# === Layout : boutons à gauche / historique à droite ===
col_left, col_right = st.columns([1, 1])

with col_left:
    pari = st.selectbox("🎯 Ton pari :", ["R", "N", "Aucun"], index=2)
    mise = st.number_input("💵 Montant de la mise (€)", min_value=mise_min, step=1.0)

    if st.button("🎲 Lancer le tirage !", use_container_width=True):

        # Tirage roulette 0–36
        tirage_num = random.randint(0, 36)
    
        # Conversion pour affichage / historique
        if tirage_num == 0:
            tirage = "0"
        else:
            tirage = "R" if tirage_num % 2 == 0 else "N"
    
        # Enregistrement historique
        st.session_state.historique.append(tirage)
        st.session_state.paris.append(pari if pari != "Aucun" else "-")
        st.session_state.mises.append(mise)
    
        # Calcul du gain
        gain = 0.0
        if tirage == "0":
            gain = -mise
        else:
            if pari == tirage:
                gain = mise
            elif pari != "Aucun":
                gain = -mise
    
        st.session_state.gains.append(gain)
        st.session_state.gain_total += gain
    
        # Feedback visuel
        if gain > 0:
            st.success(f"✅ Bravo ! Résultat : {tirage} — Gain : +{gain:.2f} €")
        elif gain < 0:
            st.error(f"❌ Raté ! Résultat : {tirage} — Perte : {gain:.2f} €")
        else:
            st.info(f"🎲 Résultat : {tirage}")


    if st.button("🔄 Réinitialiser la partie", use_container_width=True):
        st.session_state.clear()
        st.experimental_rerun()

# === HISTORIQUE À DROITE ===
with col_right:
    if st.session_state.historique:
        st.subheader("📜 Historique des derniers tirages")

        tirages_aff = st.session_state.historique[-M:]
        paris_aff = st.session_state.paris[-M:]
        mises_aff = st.session_state.mises[-M:]

        # Police plus grande ici
        st.markdown(
            f"<div style='font-size:25px'><b>Tirages :</b> {' | '.join(tirages_aff)}</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            f"<div style='font-size:25px'><b>Paris  :</b> {' | '.join(paris_aff)}</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            f"<div style='font-size:25px'><b>Mises (€) :</b> {' | '.join([f'{m:.0f}' for m in mises_aff])}</div>",
            unsafe_allow_html=True,
        )

        # === Statistiques avec police réduite ===
        st.markdown("---")
        st.subheader("📊 Statistiques générales")

        total_tirages = len(st.session_state.historique)
        # paris_valides = [p for p in st.session_state.paris if p in ["S", "E"]]
        paris_valides = [p for p in st.session_state.paris if p in ["R", "N"]]

        coups_gagnants = sum(
            1 for p, t in zip(st.session_state.paris, st.session_state.historique) if p == t
        )
        taux_reussite = (
            coups_gagnants / len(paris_valides) * 100 if paris_valides else 0.0
        )

        col_a, col_b, col_c = st.columns(3)
        col_a.markdown(f"<div style='font-size:20px'>🎯 Taux de réussite : {taux_reussite:.1f}%</div>", unsafe_allow_html=True)
        col_b.markdown(f"<div style='font-size:20px'>💰 Gain total cumulé : {st.session_state.gain_total:.2f} €</div>", unsafe_allow_html=True)
        col_c.markdown(f"<div style='font-size:20px'>🧮 Nombre de tirages : {total_tirages}</div>", unsafe_allow_html=True)

        # === Graphique gain cumulé ===
        st.markdown("---")
        st.subheader("📈 Évolution du gain cumulé")

        df = pd.DataFrame({
            "Tirage": list(range(1, len(st.session_state.gains) + 1)),
            "Gain cumulé": [sum(st.session_state.gains[:i+1]) for i in range(len(st.session_state.gains))]
        })
        st.line_chart(df.set_index("Tirage"))

        # === Tableau détaillé ===
        st.markdown("---")
        st.subheader("📊 Tableau récapitulatif complet")
        df_detail = pd.DataFrame({
            "Tirage #": list(range(1, len(st.session_state.historique) + 1)),
            "Résultat": st.session_state.historique,
            "Pari": st.session_state.paris,
            "Mise (€)": st.session_state.mises,
            "Gain (€)": st.session_state.gains
        })
        df_detail["Gain cumulé (€)"] = df_detail["Gain (€)"].cumsum()
        st.dataframe(df_detail.style.format({
            "Mise (€)": "{:.2f}",
            "Gain (€)": "{:.2f}",
            "Gain cumulé (€)": "{:.2f}"
        }))
