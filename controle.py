import urllib.request
import json

url = "https://gegevensmagazijn.tweedekamer.nl/OData/v5/Activiteit?$top=3&$format=json"

with urllib.request.urlopen(url) as r:
    data = json.loads(r.read())

for item in data["value"]:
    print(item)
  
