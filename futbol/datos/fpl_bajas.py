"""Bajas de la Premier League desde la API oficial del Fantasy (FPL), sin clave (3-dic-2026).

FotMob dejó de responder a los scripts (401 desde el 2-dic) y ESPN no publica lesiones de fútbol. FPL sí: cada jugador
trae su estado (a disponible, d en duda, i lesionado, s sancionado, u fuera del club), la probabilidad de jugar la
próxima fecha (0/25/50/75/100) y la nota del club ("Hamstring injury - Expected back 20 Dec").

    python -m futbol.datos.fpl_bajas          # imprime las bajas por equipo (no escribe nada)

espn_proximos.py las usa al escribir futbol/premier/partidos/*.json. Los nombres se emparejan con los ids de FotMob del
histórico (los mismos que usa el modelo); los que no aparecen quedan con su nombre, que el modelo también reconoce.
"""
import json
import os
import sys
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, RAIZ)

from futbol.datos.equipos_epl import codigo  # noqa: E402

URL = "https://fantasy.premierleague.com/api/bootstrap-static/"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
MOTIVO = {"i": "lesion", "s": "sancion", "d": "duda"}


def _get():
    req = urllib.request.Request(URL, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def bajas(plant=None, datos=None):
    """{código: [{jugador, nombre, motivo, regreso, p_juega}]} de los jugadores en duda, lesionados o sancionados."""
    d = datos or _get()
    eq = {t["id"]: codigo(t["name"]) for t in d.get("teams") or []}
    out = {}
    for e in d.get("elements") or []:
        st = e.get("status")
        if st not in MOTIVO:
            continue                         # disponibles, y los que ya no están en el club (u/n)
        t = eq.get(e.get("team"))
        if not t:
            continue
        ch = e.get("chance_of_playing_next_round")
        p = ch / 100 if ch is not None else (0.5 if st == "d" else 0.0)
        if p >= 1:
            continue
        nombre = f'{e.get("first_name", "")} {e.get("second_name", "")}'.strip()
        fm = plant and (plant.buscar(t, nombre) or plant.buscar(t, e.get("web_name") or ""))
        motivo = MOTIVO[st]
        if motivo == "duda":
            txt = (e.get("news") or "").lower()
            motivo = "sancion" if "suspen" in txt else "lesion" if txt else "baja"
        out.setdefault(t, []).append({"jugador": fm[0] if fm else f"{t}-fpl{e['id']}",
                                      "nombre": fm[1] if fm else nombre, "motivo": motivo,
                                      "regreso": e.get("news") or None, "p_juega": round(p, 2)})
    return out


if __name__ == "__main__":
    for t, bs in sorted(bajas().items()):
        print(t, "; ".join(f'{b["nombre"]} ({b["p_juega"]:.0%}: {b["regreso"]})' for b in bs))
