import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OUTPUT = "TweedeKamer_Commissiedebatten.ics"

BASE_URL = (
    "https://gegevensmagazijn.tweedekamer.nl/"
    "OData/v5/Activiteit"
)

COMMISSIES = {
    "LVVN",
    "VRO",
    "KGG",
    "OCW",
    "DEF",
    "I&W",
    "EZ",
}

def escape(text):
    if not text:
        return ""
    return (
        str(text)
        .replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\n", "\\n")
    )

def get_all_activities():
    url = BASE_URL + "?$top=250&$format=json"

    activities = []

    while url:
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read())

        activities.extend(data["value"])

        url = data.get("@odata.nextLink")

    return activities


def to_ics_date(value):
    dt = datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )
    return dt.strftime("%Y%m%dT%H%M%SZ")


print("Ophalen Tweede Kamer activiteiten...")

activiteiten = get_all_activities()

nu = datetime.now(timezone.utc)

ics = [
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//Tweede Kamer commissiedebatten//NL",
    "CALSCALE:GREGORIAN",
]

aantal = 0

for item in activiteiten:

    if item.get("Soort") != "Commissiedebat":
        continue

    commissie = item.get("VoortouwCommissieAfkorting")

    if commissie not in COMMISSIES:
        continue

    start = item.get("Aanvangstijd")

    if not start:
        continue

    start_dt = datetime.fromisoformat(
        start.replace("Z", "+00:00")
    )

    if start_dt < nu:
        continue

    titel = item.get("Onderwerp", "Commissiedebat")

    ics.extend([
        "BEGIN:VEVENT",
        f"UID:{item['Id']}@tweedekamer",
        f"SUMMARY:{escape(commissie + ' - ' + titel)}",
        f"DTSTART:{to_ics_date(item['Aanvangstijd'])}",
        f"DTEND:{to_ics_date(item['Eindtijd'])}",
        f"LOCATION:{escape(item.get('Locatie'))}",
        f"DESCRIPTION:{escape(item.get('VoortouwCommissieNaam'))}",
        "END:VEVENT",
    ])

    aantal += 1


ics.append("END:VCALENDAR")

Path(OUTPUT).write_text(
    "\n".join(ics),
    encoding="utf-8"
)

print("Klaar!")
print("Aantal afspraken:", aantal)
