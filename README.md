# ThermoPulse – Smart Building Monitor

Eine interaktive Streamlit-Demo für Raumklima, Wärmepumpe, Energieverbrauch
und automatische Anlagenwarnungen.

## Lokal starten

1. Python installieren.
2. Im Projektordner ein Terminal öffnen.
3. Abhängigkeiten installieren:

```bash
pip install -r requirements.txt
```

4. Webseite starten:

```bash
streamlit run app.py
```

Danach öffnet sich die Anwendung normalerweise unter:

```text
http://localhost:8501
```

## Kostenlos öffentlich bereitstellen

### 1. GitHub-Repository erstellen

- Bei GitHub anmelden.
- Ein neues Repository erstellen, zum Beispiel `thermopulse`.
- `app.py`, `requirements.txt` und den Ordner `.streamlit` hochladen.
- Änderungen speichern beziehungsweise committen.

### 2. Mit Streamlit Community Cloud verbinden

- Bei Streamlit Community Cloud mit GitHub anmelden.
- Eine neue App bereitstellen.
- Repository und Branch `main` auswählen.
- Als Startdatei `app.py` angeben.
- Optional einen freien Namen für die URL auswählen.
- Auf **Deploy** klicken.

Die öffentliche Adresse hat anschließend ungefähr dieses Format:

```text
https://dein-projektname.streamlit.app
```

## Projektstruktur

```text
thermopulse_streamlit/
├── app.py
├── requirements.txt
├── README.md
└── .streamlit/
    └── config.toml
```

## Hinweise

Die Messwerte sind simuliert. Echte Sensoren könnten später über MQTT,
Modbus, BACnet, REST oder eine Datenbank angebunden werden.
