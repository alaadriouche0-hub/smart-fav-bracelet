import sqlite3
from datetime import datetime, date
from pathlib import Path

import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).parent
DB_PATH = APP_DIR / "smart_fav_history.db"

st.set_page_config(page_title="SMART FAV BRACELET", page_icon="💙", layout="wide")

COLORS = {
    "Normal": "#16a34a",
    "Sténose": "#f59e0b",
    "Thrombose": "#dc2626",
    "Anévrisme": "#eab308",
    "Infection": "#9333ea",
    "Pseudo-anévrisme": "#ec4899",
    "Hémorragie": "#b91c1c",
}
GUIDANCE = {
    "Normal": ("Surveillance habituelle", "Poursuivre la surveillance selon le protocole du service."),
    "Sténose": ("Anomalie à évaluer", "Signaler toute modification observée à l'équipe médicale."),
    "Thrombose": ("Alerte clinique", "Alerter rapidement l'équipe médicale et suivre le protocole local."),
    "Anévrisme": ("Anomalie à évaluer", "Signaler toute modification de volume ou de l'état cutané."),
    "Infection": ("Anomalie à évaluer", "Signaler les signes locaux observés à l'équipe médicale."),
    "Pseudo-anévrisme": ("Anomalie à évaluer", "Signaler toute modification ou augmentation du gonflement."),
    "Hémorragie": ("Urgence", "Déclencher immédiatement le protocole d'urgence du service."),
}


def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            patient_ref TEXT NOT NULL,
            fav_state TEXT NOT NULL,
            observation TEXT,
            pulse INTEGER,
            temperature REAL,
            battery INTEGER,
            connection TEXT
        )""")


def load_records():
    with sqlite3.connect(DB_PATH) as con:
        return pd.read_sql_query("SELECT * FROM records ORDER BY id DESC", con)


init_db()

st.markdown("""
<style>
.main-header {background:linear-gradient(120deg,#07182e,#123c66);padding:1.5rem;border-radius:18px;color:white;text-align:center;margin-bottom:1rem}
.main-header h1 {color:#38bdf8;margin-bottom:.2rem}
.metric-card {background:#10243a;border:1px solid #244b70;border-radius:14px;padding:1rem;color:white}
.small-note {color:#9ca3af;font-size:.88rem}
</style>
<div class="main-header">
<h1>💙 SMART FAV BRACELET</h1>
<h3>Application de surveillance intelligente de la FAV</h3>
<p>Tableau de bord • Surveillance infirmière • Historique</p>
</div>
""", unsafe_allow_html=True)

st.warning("Prototype pédagogique : les données du bracelet, le Bluetooth, le pouls, la température et la batterie sont simulés. Cette application ne réalise aucun diagnostic et ne remplace pas l'évaluation clinique ni les protocoles du service.")

with st.sidebar:
    st.header("Navigation")
    page = st.radio("Ouvrir", ["Tableau de bord", "Surveillance infirmière", "Historique", "À propos"])
    st.divider()
    st.caption("SMART FAV BRACELET — prototype")

if "bracelet_on" not in st.session_state:
    st.session_state.bracelet_on = True
if "bt_connected" not in st.session_state:
    st.session_state.bt_connected = False
if "battery" not in st.session_state:
    st.session_state.battery = 85

if page == "Tableau de bord":
    st.subheader("📊 Tableau de bord")
    left, right = st.columns([1, 1])
    with left:
        st.session_state.bracelet_on = st.toggle("Marche / Arrêt du bracelet (simulation)", value=st.session_state.bracelet_on)
        st.session_state.bt_connected = st.toggle("Bluetooth (simulation uniquement)", value=st.session_state.bt_connected)
        st.session_state.battery = st.slider("Batterie simulée (%)", 0, 100, st.session_state.battery)
        fav_state = st.selectbox("État FAV enregistré manuellement", list(COLORS.keys()))
    with right:
        st.markdown("#### État de connexion")
        st.success("Bracelet activé" if st.session_state.bracelet_on else "Bracelet désactivé") if st.session_state.bracelet_on else st.error("Bracelet désactivé")
        st.info("Bluetooth simulé : connecté" if st.session_state.bt_connected else "Bluetooth simulé : déconnecté")
        st.progress(st.session_state.battery / 100, text=f"Batterie : {st.session_state.battery}%")
        st.markdown("#### Mesures de démonstration")
        c1, c2 = st.columns(2)
        c1.metric("Fréquence cardiaque", "72 bpm", help="Valeur fictive de démonstration")
        c2.metric("Température", "36,6 °C", help="Valeur fictive de démonstration")
    title, action = GUIDANCE[fav_state]
    st.markdown("---")
    st.markdown(f"### État FAV : :blue[{fav_state}]")
    st.markdown(f"**Surveillance infirmière :** {title}")
    st.write(action)
    st.caption("L'état FAV est choisi manuellement pour la démonstration. Il n'est pas détecté automatiquement par le bracelet.")
    st.markdown("#### Courbe cardiaque simulée")
    chart = pd.DataFrame({"Heure": ["08:00", "09:00", "10:00", "11:00", "12:00", "13:00"], "Pouls (bpm)": [72, 74, 73, 76, 75, 72]})
    st.line_chart(chart.set_index("Heure"))

elif page == "Surveillance infirmière":
    st.subheader("👩‍⚕️ Interface infirmière")
    st.write("Enregistrer une observation de démonstration. Utilisez une référence non nominative plutôt que des données personnelles dans ce prototype.")
    with st.form("nursing_form", clear_on_submit=True):
        patient_ref = st.text_input("Référence patient (ex. Patient-001)", placeholder="Patient-001")
        visit_date = st.date_input("Date de surveillance", value=date.today())
        fav_state = st.selectbox("État FAV observé", list(COLORS.keys()))
        observation = st.text_area("Observations infirmières", placeholder="Notes d'observation...")
        pulse = st.number_input("Fréquence cardiaque de démonstration (bpm)", min_value=0, max_value=250, value=72)
        temperature = st.number_input("Température de démonstration (°C)", min_value=25.0, max_value=45.0, value=36.6, step=0.1)
        submitted = st.form_submit_button("Enregistrer la surveillance", type="primary")
    if submitted:
        if not patient_ref.strip():
            st.error("Veuillez saisir une référence patient non nominative.")
        else:
            with sqlite3.connect(DB_PATH) as con:
                con.execute("INSERT INTO records (created_at, patient_ref, fav_state, observation, pulse, temperature, battery, connection) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (f"{visit_date.isoformat()} {datetime.now().strftime('%H:%M:%S')}", patient_ref.strip(), fav_state, observation.strip(), int(pulse), float(temperature), int(st.session_state.battery), "Simulation connectée" if st.session_state.bt_connected else "Simulation déconnectée"))
            st.success("Surveillance enregistrée dans l'historique local de cette application.")
            if fav_state == "Hémorragie":
                st.error("État sélectionné : Hémorragie. Suivre immédiatement le protocole d'urgence du service.")

elif page == "Historique":
    st.subheader("📋 Historique des surveillances")
    df = load_records()
    if df.empty:
        st.info("Aucun enregistrement pour le moment. Ajoutez une observation depuis « Surveillance infirmière ».")
    else:
        st.dataframe(df, use_container_width=True, hide_index=True)
        csv = df.to_csv(index=False).encode("utf-8-sig")
        st.download_button("Télécharger l'historique CSV", csv, file_name="Historique_FAV.csv", mime="text/csv")

elif page == "À propos":
    st.subheader("ℹ️ À propos du projet")
    st.write("SMART FAV BRACELET est un prototype d'interface de suivi et de documentation autour de la fistule artério-veineuse (FAV). Cette première version reprend les principales fonctions visibles dans le notebook Colab.")
    st.markdown("**Fonctions incluses**")
    st.markdown("- Tableau de bord et état FAV manuel\n- Commandes marche/arrêt et Bluetooth en mode simulation\n- Batterie, pouls et température de démonstration\n- Conseils de surveillance affichés à titre informatif\n- Enregistrement local des observations\n- Historique consultable et export CSV\n- Courbe cardiaque fictive")
    st.markdown("**Fonctions à réaliser plus tard**")
    st.markdown("- Connexion Bluetooth Low Energy réelle avec le matériel choisi\n- Lecture de mesures provenant de capteurs réels et validés\n- Sécurisation, authentification et hébergement adapté avant toute utilisation clinique")
    st.info("Ne saisissez pas de noms, coordonnées ou informations médicales identifiantes. La base SQLite est stockée localement dans le dossier de l'application et n'est pas conçue pour des dossiers patients réels.")

st.markdown("---")
st.caption("Version prototype 1.0 • Données de démonstration uniquement")
