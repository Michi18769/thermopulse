from __future__ import annotations

import math
import random
import time
from datetime import datetime, timedelta
from typing import Any

import pandas as pd
import streamlit as st


# ============================================================
# THERMOPULSE – SMART BUILDING MONITOR
# Eine interaktive Demo-Webseite für Gebäudetechnik-Sensoren
# ============================================================

st.set_page_config(
    page_title="ThermoPulse | Smart Building Monitor",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ------------------------------------------------------------
# DESIGN
# ------------------------------------------------------------

st.markdown(
    """
    <style>
        :root {
            --tp-bg: #07111f;
            --tp-card: rgba(18, 34, 54, 0.78);
            --tp-card-2: rgba(25, 48, 74, 0.72);
            --tp-border: rgba(123, 196, 255, 0.18);
            --tp-text: #eef7ff;
            --tp-muted: #9cb2c7;
            --tp-accent: #3dd6c6;
            --tp-blue: #4da3ff;
            --tp-warning: #ffca5c;
            --tp-danger: #ff6b7a;
        }

        .stApp {
            background:
                radial-gradient(circle at 12% 5%, rgba(38, 117, 171, 0.24), transparent 28%),
                radial-gradient(circle at 88% 2%, rgba(44, 205, 184, 0.16), transparent 26%),
                linear-gradient(145deg, #06101d 0%, #09192a 45%, #06111f 100%);
            color: var(--tp-text);
        }

        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, rgba(5, 16, 29, 0.98), rgba(10, 27, 43, 0.98));
            border-right: 1px solid var(--tp-border);
        }

        [data-testid="stMetric"] {
            background: linear-gradient(145deg, var(--tp-card), var(--tp-card-2));
            border: 1px solid var(--tp-border);
            border-radius: 18px;
            padding: 16px 18px;
            box-shadow: 0 12px 35px rgba(0, 0, 0, 0.18);
        }

        [data-testid="stMetricLabel"] {
            color: var(--tp-muted);
        }

        [data-testid="stMetricValue"] {
            color: var(--tp-text);
        }

        .tp-hero {
            padding: 24px 26px;
            border-radius: 24px;
            background:
                linear-gradient(120deg, rgba(23, 61, 92, 0.90), rgba(12, 39, 59, 0.85)),
                radial-gradient(circle at 100% 0%, rgba(61, 214, 198, 0.24), transparent 40%);
            border: 1px solid rgba(111, 209, 255, 0.22);
            box-shadow: 0 18px 55px rgba(0, 0, 0, 0.22);
            margin-bottom: 18px;
        }

        .tp-kicker {
            color: var(--tp-accent);
            font-size: 0.78rem;
            font-weight: 800;
            letter-spacing: 0.16em;
            text-transform: uppercase;
            margin-bottom: 8px;
        }

        .tp-title {
            font-size: clamp(2rem, 5vw, 3.7rem);
            line-height: 0.98;
            font-weight: 850;
            margin: 0 0 12px 0;
            letter-spacing: -0.045em;
        }

        .tp-subtitle {
            color: #b8cada;
            font-size: 1.02rem;
            max-width: 820px;
            margin: 0;
        }

        .tp-status {
            padding: 14px 18px;
            border-radius: 16px;
            font-weight: 750;
            margin: 8px 0 18px 0;
            border: 1px solid transparent;
        }

        .tp-ok {
            background: rgba(61, 214, 198, 0.12);
            border-color: rgba(61, 214, 198, 0.30);
            color: #9ff7ed;
        }

        .tp-warning {
            background: rgba(255, 202, 92, 0.12);
            border-color: rgba(255, 202, 92, 0.30);
            color: #ffe0a0;
        }

        .tp-critical {
            background: rgba(255, 107, 122, 0.12);
            border-color: rgba(255, 107, 122, 0.34);
            color: #ffb2bb;
        }

        .tp-panel {
            background: linear-gradient(145deg, var(--tp-card), var(--tp-card-2));
            border: 1px solid var(--tp-border);
            border-radius: 20px;
            padding: 18px 20px;
            margin-bottom: 12px;
            min-height: 100%;
        }

        .tp-panel h3 {
            margin-top: 0;
            margin-bottom: 10px;
        }

        .tp-chip {
            display: inline-block;
            padding: 6px 10px;
            border-radius: 999px;
            background: rgba(77, 163, 255, 0.13);
            border: 1px solid rgba(77, 163, 255, 0.25);
            color: #abd4ff;
            margin: 3px 4px 3px 0;
            font-size: 0.83rem;
        }

        .tp-system {
            display: grid;
            grid-template-columns: repeat(4, minmax(120px, 1fr));
            gap: 10px;
            margin-top: 8px;
        }

        .tp-node {
            padding: 13px;
            border-radius: 15px;
            background: rgba(7, 20, 34, 0.64);
            border: 1px solid rgba(130, 203, 255, 0.16);
            text-align: center;
        }

        .tp-node strong {
            display: block;
            margin-top: 4px;
        }

        .tp-footer {
            color: var(--tp-muted);
            font-size: 0.84rem;
            padding: 18px 2px 4px;
        }

        .stButton > button {
            border-radius: 12px;
            font-weight: 750;
            border: 1px solid rgba(100, 196, 255, 0.30);
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
        }

        .stTabs [data-baseweb="tab"] {
            border-radius: 12px;
            padding: 8px 14px;
        }

        @media (max-width: 900px) {
            .tp-system {
                grid-template-columns: repeat(2, minmax(120px, 1fr));
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ------------------------------------------------------------
# HILFSFUNKTIONEN
# ------------------------------------------------------------

def clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, value))


def occupancy_for_hour(hour: float) -> int:
    if 0 <= hour < 6:
        return random.choice([0, 0, 1])
    if 6 <= hour < 8:
        return random.choice([1, 2, 2, 3])
    if 8 <= hour < 16:
        return random.choice([0, 0, 1])
    if 16 <= hour < 23:
        return random.choice([1, 2, 2, 3, 4])
    return random.choice([0, 1])


def outdoor_temperature(hour: float) -> float:
    # Kühl am frühen Morgen, am Nachmittag wärmer.
    daily_wave = 7.2 * math.sin(((hour - 9.0) / 24.0) * 2.0 * math.pi)
    return 8.0 + daily_wave + random.uniform(-0.65, 0.65)


def evaluate_system(row: dict[str, Any]) -> tuple[list[str], list[str], int, str]:
    warnings: list[str] = []
    recommendations: list[str] = []
    risk = 0

    if row["Raumtemperatur"] < 18.0:
        warnings.append("Raumtemperatur ist zu niedrig.")
        recommendations.append("Heizkurve, Sollwert und Raumregelung prüfen.")
        risk += 15
    elif row["Raumtemperatur"] > 25.0:
        warnings.append("Raumtemperatur ist zu hoch.")
        recommendations.append("Heizbetrieb reduzieren oder Verschattung prüfen.")
        risk += 12

    if row["CO2"] > 2000:
        warnings.append("CO₂-Konzentration ist kritisch hoch.")
        recommendations.append("Sofort lüften oder Lüftungsanlage hochfahren.")
        risk += 35
    elif row["CO2"] > 1200:
        warnings.append("CO₂-Konzentration ist erhöht.")
        recommendations.append("Luftwechsel bedarfsgerecht erhöhen.")
        risk += 15

    if row["Luftfeuchtigkeit"] > 70:
        warnings.append("Sehr hohe Luftfeuchtigkeit.")
        recommendations.append("Lüftung und mögliches Schimmelrisiko prüfen.")
        risk += 25
    elif row["Luftfeuchtigkeit"] > 60:
        warnings.append("Luftfeuchtigkeit ist erhöht.")
        recommendations.append("Lüftungsverhalten kontrollieren.")
        risk += 10
    elif row["Luftfeuchtigkeit"] < 30:
        warnings.append("Raumluft ist sehr trocken.")
        recommendations.append("Luftwechsel oder Befeuchtung prüfen.")
        risk += 5

    if row["Vorlauf"] > 58:
        warnings.append("Vorlauftemperatur ist kritisch hoch.")
        recommendations.append("Heizkurve und Wärmepumpenregelung kontrollieren.")
        risk += 30

    if row["Waermepumpe_an"] and row["COP"] < 2.0:
        warnings.append("Wärmepumpe arbeitet ineffizient.")
        recommendations.append("Temperaturhub, Quelle und Volumenstrom prüfen.")
        risk += 20

    if row["Wasserdruck"] < 1.1:
        warnings.append("Anlagendruck ist zu niedrig.")
        recommendations.append("Heizkreis auf Wasserverlust untersuchen.")
        risk += 30
    elif row["Wasserdruck"] > 2.7:
        warnings.append("Anlagendruck ist zu hoch.")
        recommendations.append("Ausdehnungsgefäß und Sicherheitsventil prüfen.")
        risk += 30

    if row["Leckage"] > 0.5:
        warnings.append("Mögliche Wasserleckage erkannt.")
        recommendations.append("Wasserzufuhr und betroffene Leitungszone kontrollieren.")
        risk += 45

    risk = int(clamp(risk, 0, 100))

    if risk < 20:
        status = "OK"
    elif risk < 50:
        status = "WARNUNG"
    else:
        status = "KRITISCH"

    if not recommendations:
        recommendations.append("Alle überwachten Systeme arbeiten im Normalbereich.")

    return warnings, recommendations, risk, status


def new_state() -> dict[str, Any]:
    now = datetime.now().replace(second=0, microsecond=0)
    return {
        "time": now - timedelta(hours=6),
        "room_temp": 20.2,
        "humidity": 45.0,
        "co2": 620.0,
        "pressure": 1.85,
        "leak": 0.0,
        "hp_on": True,
        "energy_total": 0.0,
    }


def simulate_step(
    state: dict[str, Any],
    setpoint: float,
    ventilation_level: int,
    electricity_price: float,
    anomaly: str | None = None,
    step_minutes: int = 5,
) -> tuple[dict[str, Any], dict[str, Any]]:
    hour = state["time"].hour + state["time"].minute / 60.0
    people = occupancy_for_hour(hour)
    outside = outdoor_temperature(hour)

    # Hysterese der Wärmepumpe
    if state["room_temp"] < setpoint - 0.35:
        state["hp_on"] = True
    elif state["room_temp"] > setpoint + 0.35:
        state["hp_on"] = False

    heat_effect = random.uniform(0.035, 0.065) if state["hp_on"] else 0.0
    heat_loss = (outside - state["room_temp"]) * 0.0042

    state["room_temp"] += (
        heat_effect
        + heat_loss
        + people * 0.002
        + random.uniform(-0.025, 0.025)
    )

    auto_ventilation = ventilation_level
    if state["co2"] > 1100:
        auto_ventilation = max(auto_ventilation, 2)
    if state["co2"] > 1800:
        auto_ventilation = 3

    state["co2"] += (
        people * random.uniform(24, 43)
        - auto_ventilation * random.uniform(24, 42)
        + random.uniform(-14, 14)
    )
    state["co2"] = clamp(state["co2"], 420, 3500)

    state["humidity"] += (
        people * 0.08
        - auto_ventilation * 0.055
        + random.uniform(-0.24, 0.24)
    )
    state["humidity"] = clamp(state["humidity"], 25, 85)

    if state["hp_on"]:
        temperature_lift = max(20, setpoint - outside + 15)
        supply = clamp(
            28 + temperature_lift * 0.45 + random.uniform(-1.1, 1.1),
            29,
            57,
        )
        return_temp = supply - random.uniform(3.5, 7.0)
        electric_power = random.uniform(1.4, 3.4)
        cop = clamp(
            5.2 - 0.065 * (supply - outside) + random.uniform(-0.15, 0.15),
            1.5,
            5.5,
        )
        thermal_power = electric_power * cop
    else:
        supply = state["room_temp"] + random.uniform(2, 4)
        return_temp = supply - random.uniform(0.5, 1.5)
        electric_power = random.uniform(0.03, 0.10)
        cop = 0.0
        thermal_power = 0.0

    state["pressure"] = clamp(
        state["pressure"] + random.uniform(-0.015, 0.015),
        0.5,
        3.5,
    )
    state["leak"] *= 0.84

    # Gezielt ausgelöste Teststörungen
    if anomaly == "Wasserleckage":
        state["leak"] = random.uniform(0.9, 2.6)
        state["pressure"] = random.uniform(0.65, 1.0)
    elif anomaly == "Hoher CO₂-Wert":
        state["co2"] = random.uniform(2200, 3200)
    elif anomaly == "Überhitzte Wärmepumpe":
        supply = random.uniform(61, 72)
        cop = random.uniform(1.2, 1.8)
        thermal_power = electric_power * cop
    elif anomaly == "Extremer Frost":
        outside = random.uniform(-15, -8)
        if state["hp_on"]:
            cop = random.uniform(1.4, 2.0)
            thermal_power = electric_power * cop
    elif anomaly == "Fehlerhafter Anlagendruck":
        state["pressure"] = random.choice(
            [random.uniform(0.55, 0.9), random.uniform(2.9, 3.4)]
        )

    step_energy = electric_power * step_minutes / 60.0
    state["energy_total"] += step_energy
    state["time"] += timedelta(minutes=step_minutes)

    row: dict[str, Any] = {
        "Zeit": state["time"],
        "Aussentemperatur": round(outside, 2),
        "Raumtemperatur": round(state["room_temp"], 2),
        "Luftfeuchtigkeit": round(state["humidity"], 1),
        "CO2": int(state["co2"]),
        "Personen": people,
        "Waermepumpe_an": state["hp_on"],
        "Vorlauf": round(supply, 2),
        "Ruecklauf": round(return_temp, 2),
        "Spreizung": round(supply - return_temp, 2),
        "Elektrische_Leistung": round(electric_power, 2),
        "Waermeleistung": round(thermal_power, 2),
        "COP": round(cop, 2),
        "Wasserdruck": round(state["pressure"], 2),
        "Leckage": round(state["leak"], 2),
        "Energie_gesamt": round(state["energy_total"], 3),
        "Kosten_gesamt": round(state["energy_total"] * electricity_price, 2),
    }

    warnings, recommendations, risk, status = evaluate_system(row)
    row["Risiko"] = risk
    row["Status"] = status
    row["Warnungen"] = " | ".join(warnings) if warnings else "Keine"
    row["Empfehlungen"] = " | ".join(recommendations)

    return state, row


def initialize_history(
    setpoint: float,
    ventilation_level: int,
    electricity_price: float,
    steps: int = 72,
) -> None:
    state = new_state()
    rows: list[dict[str, Any]] = []

    for _ in range(steps):
        state, row = simulate_step(
            state,
            setpoint=setpoint,
            ventilation_level=ventilation_level,
            electricity_price=electricity_price,
        )
        rows.append(row)

    st.session_state.sim_state = state
    st.session_state.history = pd.DataFrame(rows)
    st.session_state.pending_anomaly = None


def run_steps(
    count: int,
    setpoint: float,
    ventilation_level: int,
    electricity_price: float,
) -> None:
    rows: list[dict[str, Any]] = []
    state = st.session_state.sim_state

    for index in range(count):
        anomaly = st.session_state.pending_anomaly if index == 0 else None
        state, row = simulate_step(
            state,
            setpoint=setpoint,
            ventilation_level=ventilation_level,
            electricity_price=electricity_price,
            anomaly=anomaly,
        )
        rows.append(row)

    st.session_state.pending_anomaly = None
    st.session_state.sim_state = state
    st.session_state.history = pd.concat(
        [st.session_state.history, pd.DataFrame(rows)],
        ignore_index=True,
    ).tail(576)


def status_banner(status: str, risk: int) -> str:
    if status == "OK":
        css_class = "tp-ok"
        icon = "●"
        text = "Anlage läuft stabil"
    elif status == "WARNUNG":
        css_class = "tp-warning"
        icon = "▲"
        text = "Mindestens ein Wert benötigt Aufmerksamkeit"
    else:
        css_class = "tp-critical"
        icon = "◆"
        text = "Kritischer Anlagenzustand erkannt"

    return (
        f'<div class="tp-status {css_class}">'
        f'{icon} {text} · Risikoscore {risk}/100'
        f"</div>"
    )


def delta_from_previous(df: pd.DataFrame, column: str, digits: int = 1) -> str | None:
    if len(df) < 2:
        return None
    delta = float(df.iloc[-1][column]) - float(df.iloc[-2][column])
    return f"{delta:+.{digits}f}"


# ------------------------------------------------------------
# SIDEBAR UND SIMULATIONSSTEUERUNG
# ------------------------------------------------------------

with st.sidebar:
    st.markdown("## 🏢 ThermoPulse")
    st.caption("Interaktive Smart-Building-Demo")

    st.markdown("### Anlagenparameter")
    setpoint = st.slider(
        "Raum-Solltemperatur",
        min_value=18.0,
        max_value=24.0,
        value=21.0,
        step=0.5,
        format="%.1f °C",
    )
    ventilation_level = st.select_slider(
        "Grundlüftung",
        options=[1, 2, 3],
        value=1,
        format_func=lambda value: {
            1: "Stufe 1 · niedrig",
            2: "Stufe 2 · normal",
            3: "Stufe 3 · hoch",
        }[value],
    )
    electricity_price = st.number_input(
        "Strompreis in €/kWh",
        min_value=0.05,
        max_value=1.50,
        value=0.32,
        step=0.01,
    )

    if "history" not in st.session_state:
        initialize_history(setpoint, ventilation_level, electricity_price)

    st.markdown("### Simulation")
    button_col_1, button_col_2 = st.columns(2)

    with button_col_1:
        if st.button("＋ 5 Minuten", use_container_width=True):
            run_steps(1, setpoint, ventilation_level, electricity_price)

    with button_col_2:
        if st.button("＋ 1 Stunde", use_container_width=True):
            run_steps(12, setpoint, ventilation_level, electricity_price)

    if st.button("24 Stunden vorsimulieren", use_container_width=True):
        run_steps(288, setpoint, ventilation_level, electricity_price)

    auto_mode = st.toggle("Live-Modus", value=False)
    refresh_seconds = st.slider(
        "Aktualisierung",
        min_value=1,
        max_value=10,
        value=3,
        disabled=not auto_mode,
        format="%d s",
    )

    st.markdown("### Störungstest")
    anomaly_choice = st.selectbox(
        "Teststörung auswählen",
        [
            "Wasserleckage",
            "Hoher CO₂-Wert",
            "Überhitzte Wärmepumpe",
            "Extremer Frost",
            "Fehlerhafter Anlagendruck",
        ],
    )

    if st.button("⚠ Störung beim nächsten Schritt auslösen", use_container_width=True):
        st.session_state.pending_anomaly = anomaly_choice
        st.success(f"{anomaly_choice} ist vorgemerkt.")

    st.markdown("---")

    if st.button("↻ Simulation zurücksetzen", use_container_width=True):
        initialize_history(setpoint, ventilation_level, electricity_price)
        st.rerun()


# ------------------------------------------------------------
# HAUPTBEREICH
# ------------------------------------------------------------

history = st.session_state.history.copy()
current = history.iloc[-1]

st.markdown(
    """
    <div class="tp-hero">
        <div class="tp-kicker">Smart Building Engineering</div>
        <div class="tp-title">ThermoPulse</div>
        <p class="tp-subtitle">
            Ein digitales Kontrollzentrum für Raumklima, Wärmepumpe,
            Energieverbrauch und Anlagenrisiken – mit simulierter Live-Sensorik.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    status_banner(str(current["Status"]), int(current["Risiko"])),
    unsafe_allow_html=True,
)

tab_dashboard, tab_analysis, tab_data, tab_project = st.tabs(
    ["Dashboard", "Analyse", "Sensordaten", "Projekt"]
)


# ------------------------------------------------------------
# TAB 1 – DASHBOARD
# ------------------------------------------------------------

with tab_dashboard:
    metric_cols = st.columns(5)

    metric_cols[0].metric(
        "Raumtemperatur",
        f'{current["Raumtemperatur"]:.1f} °C',
        delta=f'{delta_from_previous(history, "Raumtemperatur", 2)} °C',
    )
    metric_cols[1].metric(
        "CO₂",
        f'{int(current["CO2"])} ppm',
        delta=f'{delta_from_previous(history, "CO2", 0)} ppm',
        delta_color="inverse",
    )
    metric_cols[2].metric(
        "Wärmepumpen-COP",
        f'{current["COP"]:.2f}' if current["Waermepumpe_an"] else "Aus",
        delta=None,
    )
    metric_cols[3].metric(
        "Elektrische Leistung",
        f'{current["Elektrische_Leistung"]:.2f} kW',
        delta=f'{delta_from_previous(history, "Elektrische_Leistung", 2)} kW',
        delta_color="inverse",
    )
    metric_cols[4].metric(
        "Anlagendruck",
        f'{current["Wasserdruck"]:.2f} bar',
        delta=f'{delta_from_previous(history, "Wasserdruck", 2)} bar',
    )

    st.markdown("### Live-Verläufe")

    chart_left, chart_right = st.columns(2)

    with chart_left:
        climate_chart = (
            history.tail(144)
            .set_index("Zeit")[["Raumtemperatur", "Aussentemperatur"]]
        )
        st.caption("Temperaturen der letzten zwölf Stunden")
        st.line_chart(climate_chart, use_container_width=True)

    with chart_right:
        air_chart = history.tail(144).set_index("Zeit")[["CO2"]]
        st.caption("CO₂-Konzentration der letzten zwölf Stunden")
        st.line_chart(air_chart, use_container_width=True)

    lower_left, lower_middle, lower_right = st.columns([1.05, 1.05, 0.9])

    with lower_left:
        st.markdown(
            f"""
            <div class="tp-panel">
                <h3>🔥 Wärmepumpe</h3>
                <span class="tp-chip">
                    {"Eingeschaltet" if current["Waermepumpe_an"] else "Ausgeschaltet"}
                </span>
                <span class="tp-chip">Vorlauf {current["Vorlauf"]:.1f} °C</span>
                <span class="tp-chip">Rücklauf {current["Ruecklauf"]:.1f} °C</span>
                <span class="tp-chip">Spreizung {current["Spreizung"]:.1f} K</span>
                <p>
                    Aktuelle Wärmeleistung:
                    <strong>{current["Waermeleistung"]:.2f} kW</strong><br>
                    Elektrische Aufnahme:
                    <strong>{current["Elektrische_Leistung"]:.2f} kW</strong>
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with lower_middle:
        st.markdown(
            f"""
            <div class="tp-panel">
                <h3>🌬️ Raumklima</h3>
                <span class="tp-chip">{current["Luftfeuchtigkeit"]:.1f} % r. F.</span>
                <span class="tp-chip">{int(current["Personen"])} Personen</span>
                <span class="tp-chip">{current["Aussentemperatur"]:.1f} °C außen</span>
                <p>
                    Die Lüftungsregelung passt den Luftwechsel automatisch an,
                    sobald der CO₂-Wert erhöhte Bereiche erreicht.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with lower_right:
        st.markdown("#### Risikobewertung")
        st.progress(int(current["Risiko"]))
        st.write(f'**{int(current["Risiko"])} von 100 Punkten**')
        st.caption(
            f'Letzte Messung: {pd.to_datetime(current["Zeit"]).strftime("%d.%m.%Y · %H:%M Uhr")}'
        )

    st.markdown("### Automatische Diagnose")

    diagnose_left, diagnose_right = st.columns(2)

    warnings = (
        []
        if current["Warnungen"] == "Keine"
        else str(current["Warnungen"]).split(" | ")
    )
    recommendations = str(current["Empfehlungen"]).split(" | ")

    with diagnose_left:
        st.markdown("#### Erkannte Auffälligkeiten")
        if warnings:
            for warning in warnings:
                st.error(warning)
        else:
            st.success("Keine aktuelle Auffälligkeit erkannt.")

    with diagnose_right:
        st.markdown("#### Handlungsempfehlungen")
        for recommendation in recommendations:
            st.info(recommendation)

    st.markdown("### Datenfluss im Gebäude")
    st.markdown(
        f"""
        <div class="tp-system">
            <div class="tp-node">🌡️<strong>Raumsensor</strong>{current["Raumtemperatur"]:.1f} °C</div>
            <div class="tp-node">🫧<strong>Luftqualität</strong>{int(current["CO2"])} ppm</div>
            <div class="tp-node">🔥<strong>Wärmepumpe</strong>{current["COP"]:.2f} COP</div>
            <div class="tp-node">⚡<strong>Energiemodul</strong>{current["Energie_gesamt"]:.2f} kWh</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------
# TAB 2 – ANALYSE
# ------------------------------------------------------------

with tab_analysis:
    st.subheader("Betriebsanalyse")

    analysis_range = st.selectbox(
        "Auswertungszeitraum",
        ["Letzte 6 Stunden", "Letzte 12 Stunden", "Letzte 24 Stunden", "Alle Daten"],
        index=2,
    )

    range_steps = {
        "Letzte 6 Stunden": 72,
        "Letzte 12 Stunden": 144,
        "Letzte 24 Stunden": 288,
        "Alle Daten": len(history),
    }
    analysis_df = history.tail(range_steps[analysis_range])

    avg_cop_series = analysis_df.loc[
        analysis_df["Waermepumpe_an"] & (analysis_df["COP"] > 0),
        "COP",
    ]
    avg_cop = avg_cop_series.mean() if not avg_cop_series.empty else 0.0

    analysis_cols = st.columns(4)
    analysis_cols[0].metric(
        "Ø Raumtemperatur",
        f'{analysis_df["Raumtemperatur"].mean():.1f} °C',
    )
    analysis_cols[1].metric(
        "Max. CO₂",
        f'{analysis_df["CO2"].max():.0f} ppm',
    )
    analysis_cols[2].metric(
        "Ø COP im Heizbetrieb",
        f"{avg_cop:.2f}",
    )
    analysis_cols[3].metric(
        "Kritische Messungen",
        int((analysis_df["Status"] == "KRITISCH").sum()),
    )

    energy_chart = analysis_df.set_index("Zeit")[
        ["Elektrische_Leistung", "Waermeleistung"]
    ]
    st.caption("Elektrische Leistung und abgegebene Wärmeleistung")
    st.line_chart(energy_chart, use_container_width=True)

    status_counts = (
        analysis_df["Status"]
        .value_counts()
        .rename_axis("Status")
        .reset_index(name="Messungen")
    )
    st.caption("Verteilung der Anlagenzustände")
    st.bar_chart(status_counts.set_index("Status"), use_container_width=True)

    st.markdown("#### Energie und Kosten")
    energy_used = (
        analysis_df["Energie_gesamt"].iloc[-1]
        - analysis_df["Energie_gesamt"].iloc[0]
    )
    estimated_cost = max(energy_used, 0) * electricity_price

    st.write(
        f"Im gewählten Zeitraum wurden ungefähr **{max(energy_used, 0):.2f} kWh** "
        f"elektrische Energie verbraucht. Das entspricht bei "
        f"**{electricity_price:.2f} €/kWh** etwa **{estimated_cost:.2f} €**."
    )


# ------------------------------------------------------------
# TAB 3 – SENSORDATEN
# ------------------------------------------------------------

with tab_data:
    st.subheader("Sensorprotokoll")

    display_columns = [
        "Zeit",
        "Raumtemperatur",
        "Aussentemperatur",
        "Luftfeuchtigkeit",
        "CO2",
        "Vorlauf",
        "Ruecklauf",
        "COP",
        "Elektrische_Leistung",
        "Wasserdruck",
        "Leckage",
        "Risiko",
        "Status",
    ]

    table_df = history[display_columns].sort_values("Zeit", ascending=False)
    st.dataframe(
        table_df,
        use_container_width=True,
        hide_index=True,
        height=520,
    )

    csv_data = history.to_csv(index=False).encode("utf-8")
    st.download_button(
        "CSV-Datei herunterladen",
        data=csv_data,
        file_name="thermopulse_sensordaten.csv",
        mime="text/csv",
        use_container_width=True,
    )


# ------------------------------------------------------------
# TAB 4 – PROJEKT
# ------------------------------------------------------------

with tab_project:
    st.subheader("Über diese Demo")

    st.markdown(
        """
        Diese Webseite zeigt, wie ein späterer Gebäudetechnik-Sensor präsentiert
        werden könnte. Momentan werden die Messwerte simuliert. Später lassen sich
        an derselben Stelle echte Daten anbinden, zum Beispiel über:

        - **Modbus TCP / RTU** für Wärmepumpen, Zähler und Regler
        - **MQTT** für kleine Sensorgeräte und IoT-Gateways
        - **BACnet** für Gebäudeautomation
        - **REST-APIs** von Herstellern oder Cloud-Plattformen
        - **CSV- oder Datenbankimporte** für historische Auswertungen

        Die Diagnose ist regelbasiert: Grenzwerte erzeugen Warnungen,
        Risikopunkte und konkrete Handlungsempfehlungen.
        """
    )

    st.markdown("#### Nächste sinnvolle Ausbaustufen")
    st.markdown(
        """
        1. Benutzerkonten und mehrere Gebäude  
        2. Echte Sensoranbindung über MQTT oder Modbus  
        3. Speicherung in PostgreSQL oder InfluxDB  
        4. Push-Benachrichtigungen bei Leckage und Anlagenfehlern  
        5. Vergleich von Energieverbrauch, Wetter und Heizkurve  
        """
    )

    st.code(
        "streamlit run app.py",
        language="bash",
    )


st.markdown(
    """
    <div class="tp-footer">
        ThermoPulse Demo · Simulierte Messwerte · Für echte Anlagen müssen
        Sensoren, Grenzwerte und Sicherheitsfunktionen fachgerecht validiert werden.
    </div>
    """,
    unsafe_allow_html=True,
)

# Live-Modus am Ende ausführen, damit die Seite vorher vollständig angezeigt wird.
if auto_mode:
    time.sleep(refresh_seconds)
    run_steps(1, setpoint, ventilation_level, electricity_price)
    st.rerun()
