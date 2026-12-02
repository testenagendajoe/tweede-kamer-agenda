import urllib.request
import json

url = "https://gegevensmagazijn.tweedekamer.nl/OData/v4/2.0/Commissie?$format=json"

with urllib.request.urlopen(url) as response:
    data = json.loads(response.read())

zoek = ["Landbouw", "Volkshuisvesting", "Klimaat", "Onderwijs", "Defensie", "Infrastructuur", "Economische"]

for c in data["value"]:
    tekst = str(c)

    if any(x.lower() in tekst.lower() for x in zoek):
        print(c)
