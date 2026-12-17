#!/usr/bin/env python3
"""Descarrega les estadístiques de GoatCounter durant la compilació.

Genera static/stats-data.json amb els períodes de 30, 90 i 365 dies perquè la
pàgina /stats/ no hagi de cridar l'API des del navegador: així no depèn de CORS,
no exposa el token i no falla si l'API té un problema puntual.

El fitxer es poda abans de desar-lo: l'API retorna, per a cada camí, les
sèries diàries i horàries (24 números per dia i camí). Amb el període «total»
això eren 36 MB, i la pàgina només fa servir el camí i el total de cada dia.

Variable d'entorn: GOATCOUNTER_TOKEN (secret del repositori).
"""

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

SITE = os.environ.get("GOATCOUNTER_SITE", "https://40anysbluesbcn.goatcounter.com")
TOKEN = os.environ.get("GOATCOUNTER_TOKEN", "").strip()
OUT = os.environ.get("STATS_OUT", "static/stats-data.json")
PERIODS = (1, 7, 30, 90, 365, 'total')
QR_PATH = "/qr-llibre"


def api(path, params, intents=4):
    url = SITE + "/api/v0" + path + "?" + urllib.parse.urlencode(params)
    ultim = None
    for i in range(intents):
        try:
            req = urllib.request.Request(url, headers={"Authorization": "Bearer " + TOKEN})
            with urllib.request.urlopen(req, timeout=120) as resp:
                return json.load(resp)
        except Exception as e:
            ultim = e
            time.sleep(2 * (i + 1))
    raise ultim


def poda_hits(payload, inici, fi):
    """Deixa només el que fa servir la pàgina /stats/.

    Es queda el camí i el total de cada dia amb visites, dins del rang real.
    Els dies sense visites no calen perquè la pàgina ja parteix d'una llista de
    dies a zero, i les sèries horàries no es fan servir enlloc.
    """
    des_de, fins_a = inici.isoformat(), fi.isoformat()
    hits = []
    for item in payload.get("hits", []):
        series = []
        for st in item.get("stats", []):
            dia = (st.get("day") or "")[:10]
            diari = st.get("daily") or 0
            if diari and des_de <= dia <= fins_a:
                series.append({"day": dia, "daily": diari})
        if series:
            hits.append({"path": item.get("path", ""), "stats": series})
    return {"hits": hits}


def main():
    if not TOKEN:
        print("Sense GOATCOUNTER_TOKEN: no es generen les estadístiques", file=sys.stderr)
        return 0

    # Mateixa franja que calculava la pàgina: inclou el dia d'avui (hora de Barcelona).
    today = datetime.now(timezone.utc).date()   # GoatCounter compta els dies en UTC
    out = {"generated": datetime.now(ZoneInfo("Europe/Madrid")).isoformat(timespec="minutes"), "qr_path": QR_PATH, "periods": {}}

    for days in PERIODS:
        end = today
        if days == 'total':
            start = date(2020, 1, 1)   # inici del projecte
        else:
            start = today - timedelta(days=days - 1)
        rng = {"start": start.isoformat(), "end": end.isoformat()}
        # L'API de GoatCounter perd el darrer dia si la finestra es d'un sol dia;
        # demanem un dia mes i despres filtrem pel rang real.
        qstart = start - timedelta(days=1)
        try:
            out["periods"][str(days)] = {
                "range": rng,
                "hits": poda_hits(api("/stats/hits", {"limit": 500, "start": qstart.isoformat(), "end": rng["end"]}), start, end),
                "refs": api("/stats/toprefs", {"limit": 20, "start": qstart.isoformat(), "end": rng["end"]}),
            }
        except Exception as e:
            print("AVIS: no s ha pogut baixar el periode " + str(days) + ": " + str(e), file=sys.stderr)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False)
    print("escrit %s (%d KB)" % (OUT, os.path.getsize(OUT) // 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main())
