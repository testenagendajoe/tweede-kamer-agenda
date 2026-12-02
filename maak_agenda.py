import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OUTPUT = "TweedeKamer_Commissiedebatten.ics"

START_DATUM = datetime(2026, 12, 2, tzinfo=timezone.utc)
EIND_DATUM = datetime(2027, 12, 31, 23, 59, tzinfo=timezone.utc)

COMMISSIES = {
    "LVVN",
    "VRO",
    "KGG",
    "OCW",
    "DEF",
    "I&W",
    "EZ",
}

BASE_URL = (
    "https://gegevensmagazijn.tweedekamer.nl/"
    "OData/v5/Activiteit"
)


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


def parse_date(value):
    if not value:
        return None

    return datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )


def get_all_activities():
    url = (
        BASE_URL
        + "?$filter=Soort%20eq%20'Commissiedebat'"
        + "%20and%20Aanvangstijd%20ge%202026-12-02T00:00:00Z"
        + "&$orderby=Aanvangstijd"
        + "&$format=json"
    )

    results = []

    while url:
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read())

        results.extend(data["value"])

        url = data.get("@odata.nextLink")

    return results


def ics_date(value):
    dt = parse_date(value)
    return dt.strftime("%Y%m%dT%H%M%SZ")


print("Ophalen Tweede Kamer activiteiten...")

activiteiten = get_all_activities()

print("Aantal opgehaald:", len(activiteiten))

ics = [
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//Tweede Kamer commissiedebatten//NL",
    "CALSCALE:GREGORIAN",
]

aantal = 0

for item in activiteiten:

    # Alleen commissiedebatten
    if item.get("Soort") != "Commissiedebat":
        continue

    commissie = item.get("VoortouwCommissieAfkorting")

    # Alleen gewenste commissies
    if commissie not in COMMISSIES:
        continue

    start = parse_date(item.get("Aanvangstijd"))

    if not start:
        continue

    # Alleen periode tot eind 2027
    if start < START_DATUM or start > EIND_DATUM:
        continue

    onderwerp = item.get("Onderwerp") or "Commissiedebat"

    ics.extend([
        "BEGIN:VEVENT",
        f"UID:{item['Id']}@tweedekamer",
        f"SUMMARY:{escape(commissie + ' - ' + onderwerp)}",
        f"DTSTART:{ics_date(item['Aanvangstijd'])}",
        f"DTEND:{ics_date(item['Eindtijd'])}",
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

print("Agenda gemaakt:", OUTPUT)
print("Aantal debatten:", aantal)
