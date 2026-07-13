import requests

r = requests.get("https://sigla.phis.me/database.js")
r.raise_for_status()

with open("database.js", "w", encoding="utf-8") as f:
    f.write(r.text)