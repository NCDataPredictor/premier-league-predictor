"""Sonda temporal: baja respuestas de ESPN para ver qué traen (calendario, alineaciones, bajas, tabla)."""
import json, os, sys, time, urllib.request
from datetime import datetime, timedelta, timezone
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
OUT = "sonda"
os.makedirs(OUT, exist_ok=True)
def get(url, name):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.loads(r.read().decode("utf-8"))
        with open(os.path.join(OUT, name + ".json"), "w") as f:
            json.dump(d, f, indent=1)
        print("OK", name, url)
        time.sleep(0.7)
        return d
    except Exception as e:
        print("FAIL", name, url, e)
        return None
S = "https://site.api.espn.com/apis/site/v2/sports/soccer"
C = "https://sports.core.api.espn.com/v2/sports/soccer/leagues"
hoy = datetime.now(timezone.utc)
for slug in ("eng.1", "ita.1", "uefa.champions"):
    evs = []
    for i in range(-1, 12):
        dia = f"{hoy + timedelta(days=i):%Y%m%d}"
        sb = get(f"{S}/{slug}/scoreboard?dates={dia}", f"{slug}_sb_{dia}")
        evs += (sb or {}).get("events") or []
    get(f"{S}/{slug}/scoreboard", f"{slug}_scoreboard_def")
    # resúmenes: en vivo/hoy y 2 futuros
    vivos = [e for e in evs if e["status"]["type"]["state"] != "pre"][:3]
    futuros = [e for e in evs if e["status"]["type"]["state"] == "pre"][:3]
    for e in vivos + futuros:
        get(f"{S}/{slug}/summary?event={e['id']}", f"{slug}_summary_{e['status']['type']['state']}_{e['id']}")
    if evs:
        tid = evs[0]["competitions"][0]["competitors"][0]["team"]["id"]
        get(f"{S}/{slug}/teams/{tid}/roster", f"{slug}_roster_{tid}")
        get(f"{S}/{slug}/teams/{tid}", f"{slug}_team_{tid}")
        get(f"{S}/{slug}/teams/{tid}/injuries", f"{slug}_teaminj_{tid}")
        get(f"{C}/{slug}/teams/{tid}/injuries", f"{slug}_core_teaminj_{tid}")
        get(f"{C}/{slug}/seasons/2026/teams/{tid}/injuries", f"{slug}_core_s_teaminj_{tid}")
    get(f"{S}/{slug}/injuries", f"{slug}_injuries")
    get(f"{C}/{slug}/injuries", f"{slug}_core_injuries")
    get(f"https://site.api.espn.com/apis/v2/sports/soccer/{slug}/standings", f"{slug}_standings")
    get(f"{S}/{slug}/teams", f"{slug}_teams")
    if futuros:
        eid = futuros[0]["id"]
        get(f"{C}/{slug}/events/{eid}", f"{slug}_core_event_{eid}")
        get(f"{C}/{slug}/events/{eid}/competitions/{eid}/competitors/{futuros[0]['competitions'][0]['competitors'][0]['id']}/roster", f"{slug}_core_roster_{eid}")
