"""Builds src/mina/caso.json: the numbers the charts of unbidden.cl/mina draw, straight from the records of one run.

Source: satisfymath/unbidden-mina, demo/video-valor/records (the run of the video «El dinero que la mina no ve», on a
laboratory mine). Nothing is typed by hand: re-run after a new run and the page follows.

    python3 scripts/mina/caso.py [~/code/unbidden-mina/demo/video-valor/records]
"""

import json
import sys
from pathlib import Path

REC = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / "code/unbidden-mina/demo/video-valor/records").expanduser()
OUT = Path(__file__).resolve().parents[2] / "src/mina/caso.json"
load = lambda n: json.loads((REC / n).read_text())  # noqa: E731

series, nov, exp, comp, prueba = (load(n) for n in ("series.json", "novedades.json", "experimentos.json", "comprobado.json", "prueba.json"))
steps = [json.loads(line) for line in (REC / "steps.jsonl").read_text().splitlines() if line.strip()]
secs = sum(s.get("seconds", 0) for s in steps if s.get("name") in ("conectar", "ingestar", "modelo", "novedades"))
estado = load("estado.json")
points = next((int(c["detail"].split(" points")[0].split()[-1]) for c in estado["conexiones"] if c["id"] == "historiador"), 0)

NAMES = {
    "mineral_mas_duro": "Mineral más duro: el molino pasa menos",
    "colector_bajo": "Dosis de colector baja: cobre al relave",
    "turno_con_menos_potencia": "Turno de noche con menos potencia",
    "espesador_diluido": "Espesador diluido: agua al tranque",
    "consumo_alto": "Un camión que quema más petróleo",
    "espera_con_motor": "Esperas con el motor encendido",
    "chancador_vacio": "Chancador girando vacío",
}
value: dict[str, float] = {}
for f in nov["operacion"]:
    usd = (f.get("evidencia") or {}).get("usd_mes")
    if usd:
        value[f["tipo"]] = value.get(f["tipo"], 0) + usd
libro = sorted(({"label": NAMES.get(k, k), "usd_mes": round(v)} for k, v in value.items()), key=lambda r: -r["usd_mes"])

TRIAL = {
    "colector_bajo": ("Colector a su dosis", "puntos de recuperación"),
    "turno_con_menos_potencia": ("Turno de noche a plena potencia", "t/día más"),
    "espesador_diluido": ("Floculante a su dosis", "m³/h menos de agua fresca"),
}
probadas = []
for t in comp["pruebas_planta"]:
    m = t["medicion"]
    if m.get("resultado") != "mejora_probada":
        continue
    label, unit = TRIAL[t["tipo"]]
    if t["tipo"] == "colector_bajo":
        v, lo, hi, esperado = m["efecto"], m["ic_bajo"], m["ic_alto"], m["esperado"]
    elif t["tipo"] == "turno_con_menos_potencia":
        k = m["toneladas_dia"] / m["efecto"]
        v, lo, hi, esperado = m["toneladas_dia"], round(m["ic_bajo"] * k), round(m["ic_alto"] * k), m["esperado"]
    else:
        v, lo, hi, esperado = m["agua_fresca_m3_h"], m["agua_ic_bajo"], m["agua_ic_alto"], None
    probadas.append({"label": label, "unidad": unit, "valor": v, "ic": [lo, hi], "esperado": esperado, "usd_mes": round(m["usd_mes"])})

flota = next(f for f in nov["siguen"] if f["tipo"] == "produccion_no_registrada")
bot = next(e for e in exp["experimentos"] if e.get("veredicto") == "mejora" and e.get("prueba"))
bot_c = next(e for e in comp["experimentos"] if e["id"] == bot["id"])["comprobacion"]

caso = {
    "fuente": "satisfymath/unbidden-mina demo/video-valor/records · faena de laboratorio",
    "resumen": {
        "sistemas": len(estado["conexiones"]),
        "minutos_primer_informe": round(secs / 60, 1),
        "instrumentos": points,
        "usd_mes_encontrado": round(sum(value.values())),
        "usd_mes_comprobado": sum(p["usd_mes"] for p in probadas),
        "camiones": nov["camiones"],
        "camiones_con_problema": len(nov["camiones_con_problema"]),
    },
    "dias": series["dias"],
    "molino": {"tph": [round(x) for x in series["tph"]], "kwh_t": [round(x, 2) for x in series["kwh_t"]], "desde": "11-11"},
    "colector": {"dosis": [round(x, 1) for x in series["dosis"]], "rec_lab": [round(x, 2) for x in series["rec_lab"]], "desde": "13-11"},
    "libro": libro,
    "prueba": {
        "horas": prueba["horas"],
        "con_dosis": [d is not None and d > 25 for d in prueba["dosis"]],
        "muestras": [[h, r] for h, r, _ in prueba["muestras"]],
    },
    "probadas": probadas,
    "flota": {
        "ciclos": round(flota["evidencia"]["ciclos_no_registrados"]),
        "toneladas": round(flota["evidencia"]["toneladas"]),
        "por_camion": {k: round(v) for k, v in flota["evidencia"]["por_camion"].items()},
    },
    "botadero": {
        "lejos": bot["destino"], "cerca": bot["prueba"]["cerca"],
        "min_lejos": bot["media_a"], "min_cerca": bot["media_b"], "n_lejos": bot["n_a"], "n_cerca": bot["n_b"],
        "ahorro": bot["diferencia"], "ic": [bot["ic_bajo"], bot["ic_alto"]], "horas_dia": bot["ganancia"]["horas_camion_dia"],
        "despues": {"ahorro": bot_c["diferencia"], "ic": [bot_c["ic_bajo"], bot_c["ic_alto"]], "viajes": bot_c["n_a"] + bot_c["n_b"]},
        "viajes": bot["n_a"] + bot["n_b"],
    },
}
OUT.write_text(json.dumps(caso, ensure_ascii=False, indent=1) + "\n")
print(json.dumps(caso["resumen"], ensure_ascii=False), len(libro), "hallazgos con valor,", len(probadas), "probadas")
