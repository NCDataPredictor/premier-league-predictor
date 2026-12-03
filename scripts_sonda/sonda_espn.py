"""Sonda temporal 3: prueba fpl_bajas y espn_proximos en Actions (no publica nada)."""
import subprocess, sys
for c in (["python", "-m", "futbol.datos.fpl_bajas"], ["python", "-m", "futbol.datos.espn_proximos", "premier"],
          ["python", "-m", "futbol.datos.espn_proximos", "premier", "--una-vez", "401878749"]):
    print("$", " ".join(c), flush=True)
    subprocess.run(c)
subprocess.run(["git", "status", "--short"])
subprocess.run("for f in futbol/premier/partidos/2026-12-0[56]*.json; do python -c \"import json,sys;d=json.load(open('$f'));print(d['id'],d['match']['jornada'],{k:[(b['nombre'],b['p_juega'],b['jugador']) for b in v] for k,v in d['bajas'].items()})\"; done", shell=True)
