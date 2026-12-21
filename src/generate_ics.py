import requests
from icalendar import Calendar, Event
from datetime import datetime, timedelta
import os
import sys

# URL dell'API EasyPark
url = "https://webapi.easypark24.com/api/Event/GetEvent?ListParkings=1123&ListParkings=1130"

# Richiesta HTTP
try:
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    data = response.json()
except requests.RequestException as exc:
    print(f"API EasyPark non raggiungibile: {exc}", file=sys.stderr)
    sys.exit(0)
except ValueError as exc:
    print(f"Risposta EasyPark non valida: {exc}", file=sys.stderr)
    sys.exit(0)

# Se il servizio restituisce null o una risposta inattesa, mantieni il file ICS esistente.
# Questo evita che un temporaneo problema della sorgente cancelli o renda vuoto il calendario.
if data is None:
    print("API EasyPark ha restituito null: il calendario esistente viene mantenuto.", file=sys.stderr)
    sys.exit(0)
if not isinstance(data, list):
    print("Risposta EasyPark inattesa: atteso un elenco di eventi.", file=sys.stderr)
    sys.exit(0)

# Crea il calendario
calendar = Calendar()

# Aggiungi eventi
for item in data:
    try:
        event = Event()
        description = item.get("Description") or "Evento EasyPark"
        place = item.get("PlaceEventDescr")
        summary = f"{description} ({place})" if place else description
        event.add('summary', summary)

        start_time_str = item.get("Time")
        parking = (item.get("IdParkings") or [{}])[0]
        event_date_str = (parking.get("FromDate") or "")[0:10]  # Prendi solo la parte della data
        
        # Converti la stringa in un oggetto datetime
        start_str = event_date_str + " " + start_time_str


        if start_str:
            start_dt = datetime.fromisoformat(start_str)
            end_dt = start_dt + timedelta(hours=2)
            event.add('dtstart', start_dt)
            event.add('dtend', end_dt)
            calendar.add_component(event)
    except Exception as e:
        print(f"Errore nell'elaborazione di un evento: {e}")

# Assicurati che la cartella docs esista
os.makedirs("docs", exist_ok=True)

# Scrivi il file .ics
with open("docs/sansirocalendar.ics", "wb") as f:
    f.write(calendar.to_ical())

