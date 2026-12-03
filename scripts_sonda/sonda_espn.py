"""Sonda temporal 4: jornada 14 con bajas de FPL (no publica nada)."""
import subprocess, glob, json
subprocess.run(["python", "-m", "futbol.datos.espn_proximos", "premier", "--jornada", "14"])
sin = 0
for f in sorted(glob.glob("futbol/premier/partidos/2026-12-0[56]*.json")):
    d = json.load(open(f))
    for t, bs in d["bajas"].items():
        for b in bs:
            sin += "-fpl" in b["jugador"]
            print(d["id"], t, b["jugador"], b["nombre"], b["p_juega"], b["motivo"])
print("sin id de FotMob:", sin)
