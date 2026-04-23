# AISE Chatroom

Ein minimaler Classroom-Messenger mit genau einem globalen Raum. Die Anwendung ist für ein sehr einfaches Deployment auf Render ausgelegt und folgt den vorgegebenen Kernfunktionen:

- Namen eingeben
- Raum betreten
- Raum verlassen
- Nachrichten senden
- Nachrichten anzeigen

## Architektur

- **Frontend:** HTML, CSS und wenig Vanilla JavaScript
- **Backend:** Flask
- **Deployment:** Render Web Service
- **Speicher:** In-Memory im Python-Prozess

## Funktionsweise

- Ein Nutzer gibt zuerst einen Namen ein.
- Danach kann er den globalen Chatroom betreten.
- Nur anwesende Nutzer dürfen Nachrichten abrufen und senden.
- Nachrichten werden chronologisch angezeigt.
- Neue Nachrichten werden per einfachem Polling geladen.
- Anwesenheit läuft automatisch aus, wenn ein Nutzer die Anwendung nicht mehr verwendet.

## Einschränkungen

- Nachrichten und Anwesenheit werden nur im Arbeitsspeicher gehalten.
- Nach Neustart oder Redeploy sind alle Nachrichten verloren.
- Diese Lösung ist bewusst einfach und für Lern- und Demonstrationszwecke gedacht.

## Projektstruktur

```text
app.py
templates/
  index.html
static/
  style.css
requirements.txt
render.yaml
README.md
```

## Lokal starten

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Danach ist die Anwendung lokal unter `http://127.0.0.1:5000` erreichbar.

## Deployment auf Render

1. Repository auf GitHub anlegen.
2. Den Inhalt dieses ZIPs in das Repository hochladen.
3. In Render ein neues Blueprint-Deployment oder Web Service aus dem Repository erstellen.
4. Render nutzt automatisch die Angaben aus `render.yaml`.

Alternativ manuell:

- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn app:app`

## API-Endpunkte

- `GET /` – Oberfläche laden
- `POST /api/join` – Raum betreten
- `POST /api/leave` – Raum verlassen
- `GET /api/state` – Nachrichten und Anwesenheit laden
- `POST /api/messages` – Nachricht senden
- `GET /health` – Health Check

## Bezug zu den Vorgaben

Die Umsetzung orientiert sich an den bereitgestellten Artefakten:

- Domänenmodell mit **Nutzer**, **Nachricht** und **Raum**
- Features **Teilnahme am Chatroom** und **Nachrichten austauschen**
- UI-Prototyp mit den Zuständen **vor dem Betreten** und **im Raum**
- einfacher Architekturansatz mit Python, Flask und Render
