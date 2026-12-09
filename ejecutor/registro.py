"""Logger append-only (JSONL versionado en el repo). Nunca reescribe ni borra líneas."""
import json
import os
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.environ.get("MESA_REGISTRO", os.path.join(RAIZ, "registro"))
LIMA = ZoneInfo("America/Lima")


def _ruta(nombre):
    os.makedirs(DIR, exist_ok=True)
    return os.path.join(DIR, nombre)


def evento(tipo, **datos):
    """tipo: decision | cotizacion | ticket | operacion | error | rechazo | salida | rug | simulacion ..."""
    now = datetime.now(timezone.utc)
    reg = {"ts_utc": now.isoformat(), "hora_lima": now.astimezone(LIMA).strftime("%Y-%m-%d %H:%M:%S"), "tipo": tipo}
    reg.update(datos)
    with open(_ruta("eventos.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(reg, ensure_ascii=False, default=str) + "\n")
    return reg


def leccion(pos, motivo_salida, pnl):
    """Supuesto que falló + qué bloquear la próxima vez (solo en operaciones perdedoras)."""
    bloquear = []
    m = (motivo_salida or "").lower()
    if "rug" in m or "liquidez" in m:
        bloquear.append(f"creador {pos.get('dev') or '?'} y tokens con LP bloqueada < 50%")
    if "dev" in m:
        bloquear.append(f"tokens del creador {pos.get('dev') or '?'}")
    if "stop" in m:
        bloquear.append(f"estrategia {pos.get('estrategia')} con alertas del Guardián {pos.get('guardian_flags') or []}")
    if "time stop" in m or "tiempo" in m:
        bloquear.append(f"entradas {pos.get('estrategia')} sin momentum confirmado")
    reg = {"posicion": pos.get("id"), "token": pos.get("token"), "pnl_neto_usd": round(pnl, 6),
           "supuesto": pos.get("motivo"), "evidencia_en_contra": pos.get("contra"),
           "invalidacion": pos.get("invalidacion"), "veredicto_guardian": pos.get("veredicto"),
           "motivo_salida": motivo_salida, "bloquear_proxima_vez": bloquear or ["revisar manualmente: sin patrón claro"]}
    return evento("leccion", **reg) and _append("lecciones.jsonl", reg)


def _append(nombre, obj):
    now = datetime.now(timezone.utc)
    obj = dict(obj, ts_utc=now.isoformat(), hora_lima=now.astimezone(LIMA).strftime("%Y-%m-%d %H:%M:%S"))
    with open(_ruta(nombre), "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False, default=str) + "\n")
    return obj


def cuadre(obj):
    return _append("cuadre_diario.jsonl", obj)


def leer(nombre="eventos.jsonl"):
    p = _ruta(nombre)
    if not os.path.exists(p):
        return []
    out = []
    for ln in open(p, encoding="utf-8"):
        try:
            out.append(json.loads(ln))
        except ValueError:
            pass
    return out
