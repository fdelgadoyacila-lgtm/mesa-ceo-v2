#!/usr/bin/env python3
"""Mesa CEO v2 — una ronda completa de PAPER TRADING (dinero simulado; nunca Phantom, wallets ni transferencias).

Orden: Cazador -> Guardián -> Investigador -> Sentimiento -> Gráfico -> clasificación A/B/C -> Tesorero -> entradas/salidas.
Uso:
  python3 ronda.py --perfil agresivo            # ronda completa
  python3 ronda.py --perfil agresivo --precios  # solo revisa stops/objetivos de lo abierto (rápido, sin explorar)
  python3 ronda.py --perfil agresivo --final    # cierra todo al precio actual y escribe el informe final
Última línea de stdout: CAMBIOS=si|no (si se abrió o cerró algo)."""
from ejecutor.ajustes import advertencia_guardian, guardian_aprueba  # noqa: E402
import argparse
import csv
import fcntl
import json
import os
import random
import sys
import time
from datetime import datetime, timedelta, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

import cazador, clasificar, costos, datos, grafico, guardian, investigador, metricas  # noqa: E402
import estrategias, tesorero as tz, ventaja, indicadores, wallets, temprana  # noqa: E402
import gobierno, operativa, salidas, dashboard, benchmark, scalping  # noqa: E402
from config import SCALPING  # noqa: E402
from ejecutor import mesa  # noqa: E402
from config import CHAINS, CHAIN_ORDER, DIRS, LIMA, PERFILES, LIMITES  # noqa: E402

JOURNAL_COLS = ["hora_lima", "ronda", "token", "contrato", "cadena", "sector", "estrategia", "clase", "lado", "precio",
                "tamano_usd", "objetivo", "stop", "riesgo_usd", "costos_usd", "pnl_neto", "motivo", "posicion_id", "p_exito", "ev_neto_usd", "ev_R", "rr_neto", "metodo_p"]
REJECT_COLS = ["hora_lima", "ronda", "token", "contrato", "cadena", "etapa", "categoria", "motivo"]


def now_utc():
    return datetime.now(timezone.utc)


def _cat_scalp(m):
    m = m.lower()
    for k, cat in (("liquidez", "liquidez"), ("velas", "sin_velas_1m"), ("volumen", "volumen"), ("momentum", "momentum"),
                   ("compras", "compras"), ("estructura", "estructura"), ("tardía", "extendido"), ("ruta", "sin_ruta_salida"),
                   ("jupiter", "sin_ruta_salida"), ("costos", "no_cubre_costos")):
        if k in m:
            return cat
    return "otro"


def _fmt(x, f):
    return "" if x is None else format(x, f)


def lima(dt):
    return dt.astimezone(LIMA).strftime("%Y-%m-%d %H:%M:%S")


def hhmm(dt):
    return dt.astimezone(LIMA).strftime("%H:%M")


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def save_json(path, obj):
    """Escritura atómica: archivo temporal + fsync + os.replace (nunca queda un JSON a medias)."""
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, default=str)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def append_csv(path, cols, rows):
    if not rows:
        return
    nuevo = not os.path.exists(path)
    if not nuevo:   # migra la cabecera si se añadieron columnas (se llama con el candado de ronda tomado)
        with open(path, newline="", encoding="utf-8") as f:
            filas_old = list(csv.reader(f))
        if filas_old and filas_old[0] != cols:
            hdr = filas_old[0]
            with open(path + ".tmp", "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=cols)
                w.writeheader()
                for r in filas_old[1:]:
                    w.writerow({k: v for k, v in zip(hdr, r) if k in cols})
            os.replace(path + ".tmp", path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        if nuevo:
            w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in cols})


def append_jsonl(path, obj):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False, default=str) + "\n")


def nuevo_estado(P, D, perfil, now):
    meta = load_json(os.path.join(D, "meta.json"), {})
    inicio = meta.get("inicio") or now.isoformat()
    return {"mesa": "Mesa CEO v2", "perfil": perfil, "modo": "PAPEL", "capital_inicial": P["capital"], "cash": P["capital"],
            "inicio": inicio, "fin": meta.get("fin"), "day": None, "sod_equity": P["capital"], "peak_equity": P["capital"],
            "open_positions": [], "closed_positions": [], "cooldowns": {}, "vetados": {}, "vistos": {}, "rounds": 0,
            "sin_operar": 0, "relax": 0, "consec_perdidas": 0, "costos": {"gas": 0.0, "slippage": 0.0, "impuestos": 0.0},
            "equity_curve": [], "cache_guardian": {}, "cache_inv": {}, "metas_alcanzadas": {}, "fallos_ejecucion": 0}


# ---------------------------------------------------------------- sentimiento (lo llena la rutina con X)
def leer_sentimiento(D, now):
    for path in (os.path.join(D, "sentimiento.json"), os.path.join(BASE, "sentimiento.json")):
        if not os.path.exists(path):
            continue
        raw = load_json(path, {})
        toks = raw.get("tokens") if isinstance(raw, dict) else None
        if not isinstance(toks, dict):
            continue
        hora = raw.get("hora") or raw.get("generado_lima") or ""
        try:
            t = datetime.strptime(hora[:16], "%Y-%m-%d %H:%M").replace(tzinfo=LIMA)
        except ValueError:
            t = datetime.fromtimestamp(os.path.getmtime(path), tz=timezone.utc)
        edad = (now - t).total_seconds() / 60
        if edad <= 90:
            return {k.lower().lstrip("$"): datos.fnum(v.get("nota")) for k, v in toks.items() if isinstance(v, dict)}, f"{os.path.basename(path)} ({edad:.0f} min)"
        return {}, f"{os.path.basename(path)} obsoleto ({edad/60:.1f} h): ignorado"
    return {}, "sin sentimiento.json"


def nota_sent(sent, c):
    for k in ((c.get("token") or "").lower().lstrip("$"), (c.get("contract") or "").lower()):
        if k in sent and sent[k] is not None:
            return sent[k]
    return None


# ---------------------------------------------------------------- journal
def fila_evento(now, rnd, e):
    p = e["pos"]
    return {"hora_lima": lima(now), "ronda": rnd, "token": p["token"], "contrato": p["contract"], "cadena": p["chain"],
            "sector": p["sector"], "estrategia": p["estrategia"], "clase": p["clase"], "lado": e["lado"],
            "precio": f"{e['precio']:.10g}", "tamano_usd": f"{e['size']:.4f}", "objetivo": f"{p['objetivo']:.8g}",
            "stop": f"{p['stop']:.8g}", "riesgo_usd": f"{p['riesgo_usd']:.4f}", "costos_usd": f"{e['costos']:.4f}",
            "pnl_neto": f"{e['pnl']:.4f}", "motivo": e["motivo"] + (" [entrada forzada (cada 5 min)]" if p.get("entrada_forzada") else "")
                       + (f" [{p['advertencia_guardian']}]" if p.get("advertencia_guardian") else ""),
            "posicion_id": p["id"]}


def cerrar_posicion(state, P, pos, now, ev_final):
    pos["closed_at"] = now.isoformat()
    pos["exit_reason"] = ev_final["motivo"]
    state["closed_positions"].append(pos)
    state["consec_perdidas"] = state.get("consec_perdidas", 0) + 1 if pos["realized_pnl"] < 0 else 0
    mult = 2 if "stop" in ev_final["motivo"] or "invalidación" in ev_final["motivo"] or "perdedora" in ev_final["motivo"] else 1
    state["cooldowns"][pos["contract"].lower()] = (now + timedelta(minutes=P["cooldown_min"] * mult)).isoformat()


def revisar_abiertas(state, P, now, rnd, con_velas, cerrar_todo=None):
    """Gestiona salidas de lo abierto. con_velas=False => solo precio (modo --precios)."""
    filas, cerradas, parciales, fallos, sin_precio = [], [], [], [], []
    cg_ids = [p["contract"][3:] for p in state["open_positions"] if p["chain"] == "cg"]
    cg_px = datos.cg_prices(cg_ids) if cg_ids else {}
    quedan = []
    for pos in state["open_positions"]:
        if pos["chain"] == "cg":
            price = cg_px.get(pos["contract"][3:])
            velas = []
        else:
            price = datos.precio_actual(pos)
            velas = datos.gt_ohlcv(CHAINS[pos["chain"]][0], pos["pool"], "minute", 5, 40) if con_velas else []
            if not price and velas:
                price = velas[-1][4]
        if not price and pos.get("ejec"):
            price = pos.get("last_price") or pos["entry_price"]   # la decisión de salida usa la cotización de venta de Jupiter
        if not price:
            pos["sin_precio"] = pos.get("sin_precio", 0) + 1
            sin_precio.append(pos["token"])
            quedan.append(pos)
            continue
        pos.pop("sin_precio", None)
        if pos.get("ejec") and not cerrar_todo:   # módulo EXIT y RUG (valor ejecutable real vía Jupiter)
            motivo_x, px_x = salidas.revisar(state, pos, now)
            if px_x:
                price = px_x
            if motivo_x:
                cerrar_todo_pos = motivo_x
            else:
                cerrar_todo_pos = None
        else:
            cerrar_todo_pos = None
        if cerrar_todo or cerrar_todo_pos:
            cerrar_todo_m = cerrar_todo or cerrar_todo_pos
            e, cerrada = tz.vender(state, pos, 1.0, price, now, cerrar_todo_m)
            evs = [e]
            if cerrada:
                pass
            else:
                pos["last_price"] = price
        elif pos.get("ejec"):
            evs, cerrada = [], False     # scalping: las salidas las decide solo salidas.revisar (sin parciales ni trailing)
        else:
            evs, cerrada = tz.gestionar(state, P, pos, velas, price, now)
        pos["last_check_ts"] = now.timestamp()
        for e in evs:
            filas.append(fila_evento(now, rnd, e))
            if e["lado"] == "FALLO_VENTA":
                fallos.append(pos["token"])
            elif e["lado"] == "VENTA PARCIAL":
                parciales.append((pos["token"], e["pnl"], e["motivo"]))
        if cerrada:
            cerrar_posicion(state, P, pos, now, evs[-1])
            cerradas.append((pos["token"], pos["realized_pnl"], evs[-1]["motivo"]))
        else:
            quedan.append(pos)
    state["open_positions"] = quedan
    return filas, cerradas, parciales, fallos, sin_precio


def resumen_pos(p):
    chg = p["last_price"] / p["entry_price"] - 1
    return (f"{p['token']} ({p['chain']}·{p['estrategia']}·{p['clase']}) {chg:+.1%} · stop {p['stop']:.6g} · "
            f"obj {p['objetivo']:.6g}{' · parcial cobrada' if p['parcial'] else ''}")


# ---------------------------------------------------------------- anti-parálisis
def auditoria_inactividad(state, D, razones_hist, now, rnd):
    tot = {}
    for r in razones_hist:
        for k, v in r.items():
            tot[k] = tot.get(k, 0) + v
    crit = {k: v for k, v in tot.items() if k.startswith("veto:")}
    relajables = {k: v for k, v in tot.items() if not k.startswith("veto:")}
    nivel = min(3, state.get("relax", 0) + 1)
    L = [f"## Auditoría de inactividad — ronda {rnd} — {lima(now)} (Lima)",
         f"Rondas consecutivas sin abrir ni cerrar: {state['sin_operar']}. Posiciones abiertas: {len(state['open_positions'])}/{PERFILES[state['perfil']]['max_pos']}.",
         "", "**Qué filtros bloquearon (últimas 3 rondas):**"]
    L += [f"- {k}: {v}" for k, v in sorted(tot.items(), key=lambda kv: -kv[1])[:12]] or ["- (sin datos)"]
    L += ["", "**Críticos (NO se tocan):** " + (", ".join(f"{k} ({v})" for k, v in crit.items()) or "ninguno activo") +
          ". Vetos de seguridad (honeypot, mint/freeze, permisos, liquidez insuficiente, concentración extrema, clústeres): intocables.",
          "**Posiblemente demasiado estrictos:** " + (", ".join(f"{k} ({v})" for k, v in list(relajables.items())[:6]) or "ninguno"),
          "", f"**Ajuste aplicado (nivel {nivel}/3, solo no críticos):** mínimo de volumen 24h y operaciones/h x{0.7**nivel:.2f}; "
          f"R/R mínimo B -{0.1*nivel:.1f} (piso 0.8); score mínimo B -{0.5*nivel:.1f} (piso 4.0); costo máximo +{0.5*nivel:.1f}pp; "
          "búsqueda ampliada a página 2 de trending desde el nivel 2.",
          "**Alternativas:** rotar a cadenas con menos candidatos, mirar nuevos pools en las 8 cadenas, evaluar estrategias de otro régimen. "
          "**Scalping: la antigua puerta de ventaja (El Escéptico) fue sustituida por la comprobación de costos reales de Jupiter: el movimiento restante esperado debe superar todos los costos.** El anti-parálisis solo relaja filtros secundarios de búsqueda; "
          "p demostrada con datos reales, EV neto >= 0.15R, R/R neto >= 1.5, confirmación técnica con volumen y liquidez de salida NO se relajan. "
          "Si el mercado no da ventaja neta tras costos, la mesa se queda en efectivo (no fabrica operaciones).", ""]
    with open(os.path.join(D, "auditorias.md"), "a", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    state["relax"] = nivel
    return nivel


# ---------------------------------------------------------------- ronda completa
def ronda(perfil, D, P, args):
    t0 = time.time()
    now = now_utc()
    state = load_json(os.path.join(D, "estado.json"), None) or nuevo_estado(P, D, perfil, now)
    state["rounds"] += 1
    rnd = state["rounds"]
    dry = bool(getattr(args, "dry_run", False))
    store_v = ventaja.cargar(D)
    gate_log = []
    errores, avisos = [], []
    datos.STATS.clear()
    fin = datos.parse_iso(state.get("fin"))
    if fin and now >= fin:
        return final(perfil, D, P, args, state)
    salida = []
    for _k in operativa.RONDA:
        operativa.RONDA[_k].clear()
    if gobierno.activo("solana"):
        try:
            benchmark.iniciar_si_falta()
        except Exception as e:
            errores.append(f"benchmark: {type(e).__name__}: {e}")
        # recuperación tras un fallo + persistencia durante la ronda + capital (reserva de SOL dentro de los $15)
        if state.get("ronda_en_curso"):
            avisos.append(f"RECUPERACIÓN: la ronda {state['ronda_en_curso']} no terminó (última procesada: {state.get('ultima_ronda_procesada')})")
            operativa.alerta("RECUPERACIÓN", f"la ronda {state['ronda_en_curso']} anterior no terminó; se reconcilia el estado")
        rec = mesa.recuperar(state)
        if rec:
            avisos.append(rec)
        state["ronda_en_curso"] = rnd
        if not dry:
            mesa.PERSISTIR[0] = lambda: save_json(os.path.join(D, "estado.json"), state)
        try:
            gobierno.preparar_capital(state, mesa._precio_sol())
        except Exception as e:
            errores.append(f"capital: {type(e).__name__}: {e}")

    # 0) límites y metas
    avisos += tz.actualizar_limites(state, P, now)
    gobierno.chequear_paros(state, tz.equity(state))

    # 1) salidas
    filas, cerradas, parciales, fallos, sin_precio = [], [], [], [], []
    try:
        filas, cerradas, parciales, fallos, sin_precio = revisar_abiertas(state, P, now, rnd, True)
    except Exception as e:
        errores.append(f"salidas: {type(e).__name__}: {e}")
    tz.actualizar_limites(state, P, now)
    if dry:
        state["pausa"] = None   # prueba en seco: evalúa la puerta aunque exista PAUSA_ENTRADAS (nada se persiste)

    razones, rechazos, vetos_log = {}, [], []
    abiertas_ahora, fallidas = [], []
    n_exam = n_prelim = 0
    cadenas, fuentes, regimen = {}, [], {"nombre": "desconocido", "detalle": "no calculado"}
    candidatos_ids, vetos_txt, sin_datos, planes_info, clases = [], [], [], [], {"A": 0, "B": 0, "C": 0}
    sent_info = ""
    explorado = False
    wl_listos, wl_txt, tp_listos, tp_txt = [], "", [], ""
    try:
        # 2) Cazador
        vet = {k for k, v in state["vetados"].items() if (datos.parse_iso(v["hasta"]) or now) > now}
        state["vetados"] = {k: v for k, v in state["vetados"].items() if k in vet}
        if guardian_aprueba("REJECTED"):
            vet = set()   # papel: la lista negra del Guardián no bloquea (solo advertencia)
        tenidos = {p["contract"].lower() for p in state["open_positions"]}
        cds = {k: v for k, v in state["cooldowns"].items() if (datos.parse_iso(v) or now) > now}
        state["cooldowns"] = cds
        datos.set_deadline(t0 + P["tiempo_max_ronda"] * 0.40)
        cands, info = cazador.explorar(state, P, rnd, now, deadline=t0 + P["tiempo_max_ronda"] * 0.40)
        datos.set_deadline(t0 + P["tiempo_max_ronda"] * 0.80)
        explorado = True
        cadenas, fuentes = info["cadenas"], info["fuentes"]
        regimen = estrategias.detectar_regimen(info["markets"])
        if regimen["nombre"] == "desconocido" and state.get("regimen"):
            regimen = dict(state["regimen"], detalle="(último conocido) " + state["regimen"]["detalle"])
        else:
            state["regimen"] = regimen
        n_exam = len(cands)
        prio, reserva, rech, razones, n_prelim = cazador.seleccionar(cands, state, P, rnd, now, tenidos, set(cds), vet)
        for c, et, cat, mot in rech:
            rechazos.append({"hora_lima": lima(now), "ronda": rnd, "token": c["token"], "contrato": c["contract"], "cadena": c["chain"],
                             "etapa": et, "categoria": cat, "motivo": mot})
        candidatos_ids = [f"{c['token']}({c['chain']})" for c in prio]
        operativa.RONDA["candidatos"].extend(cands)

        # 2b) Detección temprana (pools < 30 min + compras >= $100): prioridad sobre las demás estrategias
        try:
            tp_listos, tp_txt = temprana.paso(state, D, P, now, rnd, info["markets"], state["cache_guardian"], dry)
        except Exception as e:
            errores.append(f"temprana: {type(e).__name__}: {e}")

        # 3) Guardián (sobre prioritarios; si veta, tira de la reserva)
        pasaron, cola, checks = [], list(prio) + list(reserva), 0
        paused = bool(state.get("pausa"))
        while cola and len(pasaron) < P["n_candidatos"] and checks < P["max_guardian"] and time.time() - t0 < P["tiempo_max_ronda"] * 0.45:
            c = cola.pop(0)
            if len(state["open_positions"]) + len(abiertas_ahora) >= P["max_pos"] and len(pasaron) >= 2:
                break
            checks += 1
            g = guardian.revisar(c, P, state["cache_guardian"], now.timestamp())
            c["guardian"] = g
            operativa.RONDA["guardian"].append((c["token"], g.get("veredicto", "?"), (g.get("resumen") or "; ".join(g.get("notas") or []))[:160]))
            if not guardian_aprueba(g.get("veredicto")) and g["resultado"] == "SIN_DATOS":
                sin_datos.append(c["token"]); razones["sin_datos_seguridad"] = razones.get("sin_datos_seguridad", 0) + 1
                rechazos.append({"hora_lima": lima(now), "ronda": rnd, "token": c["token"], "contrato": c["contract"], "cadena": c["chain"],
                                 "etapa": "guardian", "categoria": "sin_datos", "motivo": "; ".join(g["notas"])})
                continue
            if not guardian_aprueba(g.get("veredicto")) and g["resultado"] == "VETO":
                cod = g["flags"][0]["cod"] if g["flags"] else "?"
                razones[f"veto:{cod}"] = razones.get(f"veto:{cod}", 0) + 1
                vetos_txt.append(f"{c['token']} ({c['chain']}): {g['resumen']}")
                vetos_log.append({"hora_lima": lima(now), "ronda": rnd, "token": c["token"], "contrato": c["contract"], "cadena": c["chain"],
                                  "vetos": g["vetos"], "fuentes": g["fuentes"], "evidencia": g["evidencia"], "liquidez": c.get("liquidity")})
                if c["chain"] != "cg":
                    state["vetados"][c["contract"].lower()] = {"hasta": (now + timedelta(hours=12)).isoformat(), "motivo": g["resumen"][:200]}
                rechazos.append({"hora_lima": lima(now), "ronda": rnd, "token": c["token"], "contrato": c["contract"], "cadena": c["chain"],
                                 "etapa": "guardian", "categoria": "veto:" + cod, "motivo": g["resumen"]})
                continue
            pasaron.append(c)

        # 3b) Seguimiento de wallets (señales on-chain; fuentes gratis)
        try:
            wl_listos, wl_txt = wallets.paso(state, D, P, pasaron, now, rnd, dry, state["cache_guardian"])
        except Exception as e:
            errores.append(f"wallets: {type(e).__name__}: {e}")

        # 4) Investigador + 5) Sentimiento
        sent, sent_info = leer_sentimiento(D, now)
        for c in pasaron:
            c["inv"] = investigador.investigar(c, P, state["cache_inv"], now, now.timestamp())
            c["sector"] = (c.get("inv") or {}).get("sector") or c.get("sector") or "desconocido"
            c["nota_sent"] = nota_sent(sent, c)
        pesos = metricas.pesos_aprendidos(state)

        # 6) SCALPING: señales de 1 min + costos reales de ida y vuelta (Jupiter) + ruta de salida
        evaluados = []
        for c in pasaron:
            if time.time() - t0 > P["tiempo_max_ronda"] * 0.80:
                razones["tiempo_agotado"] = razones.get("tiempo_agotado", 0) + 1
                break
            monto_eval = gobierno.tamano_compuesto(state) if gobierno.compuesto_aplica() else min(LIMITES["max_por_operacion_usd"], max(1.0, state.get("cash", 0.0) - 0.05))
            ev = scalping.evaluar(c, monto_eval, now.timestamp())
            c["scalp"] = ev
            if not ev["ok"]:
                cat = "scalping:" + _cat_scalp(ev["motivos"][0] if ev["motivos"] else "sin señal")
                razones[cat] = razones.get(cat, 0) + 1
                rechazos.append({"hora_lima": lima(now), "ronda": rnd, "token": c["token"], "contrato": c["contract"], "cadena": c["chain"],
                                 "etapa": "scalping", "categoria": cat, "motivo": "; ".join(ev["motivos"])[:600]})
                planes_info.append(f"{c['token']}({c['chain']}) NO: {(ev['motivos'] or ['?'])[0][:70]}")
                continue
            plan = ev["plan"]
            c["plan"], c["clase"], c["clase_motivos"], c["rr_neto"] = plan, "B", [], plan["rr"]
            c["an"] = {"s": {"atr_pct": plan["atr_pct"]}, "l": None}
            c["costos_scalp"] = {k: v for k, v in (ev["costos"] or {}).items() if k not in ("qc", "qv")}
            c["senales_scalp"] = ev["senales"]
            clases["B"] += 1
            planes_info.append(f"{c['token']}({c['chain']}) SCALP ok · esperado {plan['esperado_pct']:.2%} vs costos {plan['costo_pct']:.2%}")
            evaluados.append(c)

        # Estrategias adicionales (seguimiento de wallets / detección temprana) quedan fuera: la mesa es de scalping 1-5 min.

        # 8) Tesorero: entradas
        evaluados.sort(key=lambda c: (c["plan"]["estrategia"] == temprana.EST, c["clase"] == "A", c["plan"]["score"] * max(c["rr_neto"], 0)), reverse=True)
        for c in evaluados:
            if state.get("pausa"):
                razones["pausa_riesgo"] = razones.get("pausa_riesgo", 0) + 1
                rechazos.append({"hora_lima": lima(now), "ronda": rnd, "token": c["token"], "contrato": c["contract"], "cadena": c["chain"],
                                 "etapa": "tesorero", "categoria": "pausa", "motivo": state["pausa"]})
                continue
            if len(abiertas_ahora) + len(fallidas) >= P["max_nuevas"]:
                razones["max_nuevas_ronda"] = razones.get("max_nuevas_ronda", 0) + 1
                continue
            motivo = tz.permitido(state, P, c, c["sector"], c.get("narrativa"))
            if motivo:
                razones["cupo/correlacion"] = razones.get("cupo/correlacion", 0) + 1
                rechazos.append({"hora_lima": lima(now), "ronda": rnd, "token": c["token"], "contrato": c["contract"], "cadena": c["chain"],
                                 "etapa": "tesorero", "categoria": "cupo", "motivo": motivo})
                continue
            cst = costos.estimar(c, max(P["tam_min"], 1.0), c["plan"]["atr_pct"], c["guardian"]["buy_tax"], c["guardian"]["sell_tax"])
            size, why = tz.dimensionar(state, P, c["clase"], c["plan"], cst)
            if c["plan"]["estrategia"] == wallets.EST:   # regla 5 de la estrategia: 7% del capital, <=3% mcap, impacto bajo
                size, why = wallets.tamano(state, c, P, tz.equity(state))
            elif c["plan"]["estrategia"] == temprana.EST:   # 40% del efectivo (x factor por riesgos moderados), <=3% mcap
                size, why = temprana.tamano(state, c, c.get("tam_factor", 1.0))
            if gobierno.compuesto_aplica():   # papel: interés compuesto (ingreso neto de la última cerrada; $5 si no hay)
                size = gobierno.tamano_compuesto(state)
            if size <= 0:
                razones["tamano"] = razones.get("tamano", 0) + 1
                rechazos.append({"hora_lima": lima(now), "ronda": rnd, "token": c["token"], "contrato": c["contract"], "cadena": c["chain"],
                                 "etapa": "tesorero", "categoria": "tamano", "motivo": why})
                continue
            cst = costos.estimar(c, size, c["plan"]["atr_pct"], c["guardian"]["buy_tax"], c["guardian"]["sell_tax"])
            # --- SCALPING: costos con cotizaciones REALES de Jupiter (ida y vuelta) para el tamaño final; el movimiento
            #     restante esperado debe superar todos los costos (+ margen). Sustituye a la antigua puerta de ventaja.
            gate = {"ok": False, "p": None, "ev_R": None, "ev_usd": None, "rr_neto": None, "metodo": "scalping: costos reales Jupiter", "motivos": []}
            try:
                cs = scalping.costos_ida_vuelta(c["contract"], size)
            except Exception as e:
                cs = None
                gate["motivos"] = [f"cotización Jupiter falló ({type(e).__name__}: {e})"]
            if cs is None:
                gate["motivos"] = gate["motivos"] or ["sin ruta real de salida (Jupiter no cotiza la venta)"]
            else:
                plan = c["plan"]
                neto_esp = plan["esperado_pct"] - cs["costos_totales_pct"]
                c["costos_scalp"] = {k: v for k, v in cs.items() if k not in ("qc", "qv")}
                plan["costo_pct"] = cs["costos_totales_pct"]
                plan["objetivo_neto_pct"] = max(neto_esp, SCALPING["margen_neto_min_pct"])
                gate["ok"] = neto_esp >= SCALPING["margen_neto_min_pct"]
                gate["ev_usd"] = size * neto_esp
                if not gate["ok"]:
                    gate["motivos"] = [f"movimiento esperado {plan['esperado_pct']:.2%} no supera costos reales {cs['costos_totales_pct']:.2%} + margen"]
            gate_log.append({"token": c["token"], "cadena": c["chain"], "estrategia": c["plan"]["estrategia"], "ok": gate["ok"],
                             "p": None, "ev_R": None, "rr_neto": None, "n": None, "motivos": gate["motivos"][:3]})
            if not gate["ok"]:
                razones["scalping:no_cubre_costos"] = razones.get("scalping:no_cubre_costos", 0) + 1
                rechazos.append({"hora_lima": lima(now), "ronda": rnd, "token": c["token"], "contrato": c["contract"], "cadena": c["chain"],
                                 "etapa": "scalping", "categoria": "scalping:no_cubre_costos", "motivo": "; ".join(gate["motivos"])[:600]})
                continue
            pos, fallo = tz.abrir(state, P, c, c["plan"], c["clase"], size, cst, now, rnd, c["guardian"], c["inv"], c["sector"],
                                  c.get("narrativa"), c.get("nota_sent"))
            if not fallo and pos["estrategia"] == temprana.EST:
                pos["max_min"] = temprana.MAX_MIN
                pos["temprana"] = c.get("temprana")
            if not fallo:
                pos["ventaja"] = {k: gate.get(k) for k in ("p", "ev_R", "ev_usd", "rr_neto", "metodo", "n", "pools", "riesgo_usd", "ganancia_usd")}
            if fallo and fallo.get("lado") == "NO_TRADE":   # no operar es válido: se registra como rechazo, no como fallo
                cat = "no_trade"
                razones[cat] = razones.get(cat, 0) + 1
                rechazos.append({"hora_lima": lima(now), "ronda": rnd, "token": c["token"], "contrato": c["contract"], "cadena": c["chain"],
                                 "etapa": "gobierno", "categoria": cat, "motivo": fallo["motivo"][:600]})
                continue
            if fallo:
                fallidas.append(c["token"])
                filas.append({"hora_lima": lima(now), "ronda": rnd, "token": c["token"], "contrato": c["contract"], "cadena": c["chain"],
                              "sector": c["sector"], "estrategia": c["plan"]["estrategia"], "clase": c["clase"], "lado": "FALLO_ENTRADA",
                              "precio": f"{c['price']:.10g}", "tamano_usd": "0", "costos_usd": f"{fallo['costos']:.4f}",
                              "pnl_neto": f"{fallo['pnl']:.4f}", "motivo": fallo["motivo"]})
                continue
            abiertas_ahora.append(pos)
            filas.append({"hora_lima": lima(now), "ronda": rnd, "token": pos["token"], "contrato": pos["contract"], "cadena": pos["chain"],
                          "sector": pos["sector"], "estrategia": pos["estrategia"], "clase": pos["clase"], "lado": "COMPRA",
                          "precio": f"{pos['entry_price']:.10g}", "tamano_usd": f"{pos['size_usd']:.4f}", "objetivo": f"{pos['objetivo']:.8g}",
                          "stop": f"{pos['stop']:.8g}", "riesgo_usd": f"{pos['riesgo_usd']:.4f}",
                          "costos_usd": f"{pos['costos_pagados']:.4f}", "pnl_neto": "",
                          "motivo": f"{pos['motivo']} | {pos.get('advertencia_guardian') or ('Guardián: ' + str(pos['guardian']))} | Inv: {pos['investigador']} | "
                                    f"{pos['invalidacion']} | R/R plan {pos['rr_plan']:.2f} | régimen {regimen['nombre']}",
                          "posicion_id": pos["id"], "p_exito": "", "ev_neto_usd": _fmt(gate.get("ev_usd"), ".4f"),
                          "ev_R": "", "rr_neto": _fmt(pos.get("rr_plan"), ".2f"), "metodo_p": gate.get("metodo", "")})
    except Exception as e:
        import traceback
        errores.append(f"flujo: {type(e).__name__}: {e} @ {traceback.format_exc().splitlines()[-3].strip()}")

    # 9) anti-parálisis
    opero = bool(abiertas_ahora or cerradas or parciales)
    state["sin_operar"] = 0 if (abiertas_ahora or cerradas) else state["sin_operar"] + 1
    if abiertas_ahora:
        state["relax"] = 0
    hist = state.setdefault("razones_hist", [])
    hist.append(razones)
    del hist[:-3]
    if state["sin_operar"] >= 3 and state["sin_operar"] % 3 == 0 and explorado:
        nivel = auditoria_inactividad(state, D, hist, now, rnd)
        avisos.append(f"AUDITORÍA DE INACTIVIDAD ({state['sin_operar']} rondas sin operar): ver auditorias.md; relajación no crítica nivel {nivel}")

    # 10) persistencia
    eq = tz.equity(state)
    gobierno.chequear_paros(state, eq)
    state["equity"] = eq
    state["last_round"] = now.isoformat()
    state["ultima_ronda_procesada"] = rnd
    state["ronda_en_curso"] = None
    state["regimen_actual"] = regimen
    state["equity_curve"].append({"t": lima(now), "equity": round(eq, 4)})
    del state["equity_curve"][:-600]
    ventaja.guardar(D, store_v)
    if not dry:
        save_json(os.path.join(D, "estado.json"), state)
        append_csv(os.path.join(D, "journal.csv"), JOURNAL_COLS, filas)
        append_csv(os.path.join(D, "rejections.csv"), REJECT_COLS, rechazos)
        for v in vetos_log:
            append_jsonl(os.path.join(D, "vetos.jsonl"), v)
        try:
            dashboard.generar(state, D, {"errores": errores, "candidatos": candidatos_ids})
        except Exception as e:
            errores.append(f"dashboard: {type(e).__name__}: {e}")
        save_json(os.path.join(D, "estado.json"), state)
    datos.set_deadline(None)
    api = {h: dict(v) for h, v in datos.STATS.items()}
    malos = [f"{h}: {v['fallo']} fallos, {v['429']} límites(429)" for h, v in api.items() if v["fallo"] or v["429"]]
    rec = {"ronda": rnd, "hora_lima": lima(now), "regimen": regimen["nombre"], "cadenas": cadenas, "examinados": n_exam,
           "pasan_filtros": n_prelim, "candidatos": candidatos_ids, "vetos": vetos_txt, "sin_datos": sin_datos,
           "clases": clases, "abrio": [p["token"] for p in abiertas_ahora], "cerro": [c[0] for c in cerradas],
           "equity": round(eq, 4), "razones": razones, "errores": errores, "api": api, "relax": state.get("relax", 0),
           "sin_operar": state["sin_operar"], "dur_s": round(time.time() - t0, 1), "ventaja": gate_log, "wallets": wl_txt, "temprana": tp_txt}
    if not dry:
        append_jsonl(os.path.join(D, "rondas.jsonl"), rec)

    # ---- informe corto (decisiones primero)
    m = metricas.calcular(state)
    L = [f"=== Mesa CEO v2 [{perfil}] · ronda {rnd} · {hhmm(now)} Lima · PAPEL ==="]
    L.append("DECISIONES:")
    for p in abiertas_ahora:
        L.append(f"  ABRIÓ {p['token']} ({p['chain']}, {p['sector']}) · {p['estrategia']} · clase {p['clase']} · ${p['size_usd']:.2f} · "
                 f"stop {p['stop']:.6g} (-{p['stop_pct']:.1%}) · objetivo {p['objetivo']:.6g} (+{(p['objetivo']/p['entry_price']-1):.1%}) · riesgo ${p['riesgo_usd']:.2f} · {p['motivo'][:90]}")
        v = p.get("ventaja") or {}
        if v.get("p") is not None:
            L.append(f"    Escéptico: p={v['p']:.0%} · EV neto ${v['ev_usd']:+.3f} ({v['ev_R']:+.2f}R) · R/R neto {v['rr_neto']:.2f} · {v['n']} señales/{v['pools']} pools")
    for t in fallidas:
        L.append(f"  FALLO DE EJECUCIÓN al comprar {t} (simulado; se pagó gas)")
    for tkn, pnl, mot in cerradas:
        L.append(f"  CERRÓ {tkn} · PnL neto ${pnl:+.3f} · {mot}")
    for tkn, pnl, mot in parciales:
        L.append(f"  PARCIAL {tkn} · ${pnl:+.3f} · {mot}")
    for t in fallos:
        L.append(f"  FALLO DE VENTA en {t} (riesgo de venta); reintento en la próxima ronda")
    if not (abiertas_ahora or cerradas or parciales or fallidas or fallos):
        why = ", ".join(f"{k} {v}" for k, v in sorted(razones.items(), key=lambda kv: -kv[1])[:4]) or "sin candidatos útiles"
        L.append(f"  Sin operaciones. Qué se buscó/encontró: {n_exam} tokens, {n_prelim} pasan filtros, {len(candidatos_ids)} prioritarios, "
                 f"{sum(clases.values())} analizados (A{clases['A']}/B{clases['B']}/C{clases['C']}). Bloqueos: {why}")
    for a in avisos:
        L.append(f"  ⚠ {a}")
    if tp_txt:
        L.append("  " + tp_txt)
    if wl_txt:
        L.append("  " + wl_txt)
    if gate_log:
        ap = sum(1 for g in gate_log if g["ok"])
        L.append(f"  Escéptico: {ap}/{len(gate_log)} candidatos aprobados" + "".join(
            f"\n    ✗ {g['token']} ({g['estrategia']}): {g['motivos'][0][:110]}" for g in gate_log if not g["ok"] and g["motivos"][:1])[:900])
    if dry:
        L.append("  [PRUEBA EN SECO: no se guardó nada ni se abrió nada]")
    if state.get("pausa"):
        L.append(f"  ⏸ Entradas en pausa: {state['pausa']}")
    L.append(f"Capital ${m['capital_actual']:.3f} ({m['rentabilidad_pct']:+.1%}) · realizado ${m['realizado']:+.3f} · no realizado ${m['no_realizado']:+.3f} · efectivo ${state['cash']:.2f}")
    if state["open_positions"]:
        L.append("Abiertas: " + " | ".join(resumen_pos(p) for p in state["open_positions"]))
    L.append(f"Exploración: {', '.join(f'{k} {v}' for k, v in cadenas.items() if v)} · {n_exam} tokens examinados · régimen {regimen['nombre']} ({regimen['detalle']})")
    L.append(f"Candidatos: {', '.join(candidatos_ids) or 'ninguno'} · Vetos: {len(vetos_txt)}" + (" → " + " || ".join(vetos_txt[:3]) if vetos_txt else "")
             + (f" · sin datos: {', '.join(sin_datos)}" if sin_datos else ""))
    if planes_info:
        L.append("Análisis: " + " | ".join(planes_info[:6]))
    L.append(f"Sentimiento: {sent_info or 'no consultado'} · Fuentes: {'; '.join(fuentes)}")
    if malos or errores or sin_precio:
        L.append("Incidencias: " + "; ".join(malos + errores + [f"sin precio: {', '.join(sin_precio)}"] * bool(sin_precio)))
    L.append(f"Duración {rec['dur_s']}s · rondas sin operar: {state['sin_operar']} · relajación no crítica: nivel {state.get('relax', 0)}")
    L.append("CAMBIOS=" + ("si" if (abiertas_ahora or cerradas or parciales) else "no"))
    print("\n".join(L))


def precios(perfil, D, P):
    now = now_utc()
    state = load_json(os.path.join(D, "estado.json"), None)
    if not state or not state["open_positions"]:
        print("Mesa CEO v2: sin posiciones abiertas que revisar.\nCAMBIOS=no")
        return
    filas, cerradas, parciales, fallos, sin_precio = revisar_abiertas(state, P, now, state["rounds"], False)
    tz.actualizar_limites(state, P, now)
    eq = tz.equity(state)
    state["equity"] = eq
    state["equity_curve"].append({"t": lima(now), "equity": round(eq, 4)})
    del state["equity_curve"][:-600]
    save_json(os.path.join(D, "estado.json"), state)
    append_csv(os.path.join(D, "journal.csv"), JOURNAL_COLS, filas)
    print(f"=== Mesa CEO v2 [{perfil}] · revisión de precios · {hhmm(now)} Lima ===")
    for t, pnl, mot in cerradas:
        print(f"  CERRÓ {t} · ${pnl:+.3f} · {mot}")
    for t, pnl, mot in parciales:
        print(f"  PARCIAL {t} · ${pnl:+.3f} · {mot}")
    print(f"Capital ${eq:.3f} · efectivo ${state['cash']:.2f} · abiertas: " + (" | ".join(resumen_pos(p) for p in state["open_positions"]) or "ninguna"))
    print("CAMBIOS=" + ("si" if (cerradas or parciales) else "no"))


def final(perfil, D, P, args, state=None):
    now = now_utc()
    state = state or load_json(os.path.join(D, "estado.json"), None)
    if not state:
        print("Mesa CEO v2: no hay estado.\nCAMBIOS=no")
        return
    filas, cerradas, _, fallos, sin_precio = revisar_abiertas(state, P, now, state["rounds"], False, cerrar_todo="cierre final de la simulación (24 h)")
    for _ in range(3):   # reintenta ventas fallidas (riesgo de venta)
        if not state["open_positions"]:
            break
        f2, c2, _, _, _ = revisar_abiertas(state, P, now, state["rounds"], False, cerrar_todo="cierre final (reintento)")
        filas += f2; cerradas += c2
    eq = tz.equity(state)
    state["equity"] = eq
    state["terminado"] = lima(now)
    state["equity_curve"].append({"t": lima(now), "equity": round(eq, 4)})
    save_json(os.path.join(D, "estado.json"), state)
    append_csv(os.path.join(D, "journal.csv"), JOURNAL_COLS, filas)
    m = metricas.calcular(state)
    ini = datos.parse_iso(state["inicio"])
    L = [f"# Mesa CEO v2 [{perfil}] — INFORME FINAL", f"Cierre: {lima(now)} (Lima) · inicio {lima(ini)} · rondas {state['rounds']} · PAPEL (sin dinero real)", ""]
    L.append(metricas.texto(m))
    metas = state.get("metas_alcanzadas") or {}
    L.append("Metas: " + (", ".join(f"${float(k):.0f} a las {hhmm(datos.parse_iso(v))}" for k, v in metas.items()) if metas else
                          f"ninguna alcanzada (objetivos {', '.join('$%d' % g for g in P['metas'])}); capital final ${eq:.2f}"))
    if sin_precio:
        L.append(f"⚠ Sin precio al cierre (valoradas al último precio): {', '.join(sin_precio)}")
    if state["open_positions"]:
        L.append("⚠ Posiciones que no se pudieron vender (riesgo de venta): " + ", ".join(p["token"] for p in state["open_positions"]))
    L += ["", "## Operaciones cerradas"]
    for p in state["closed_positions"]:
        L.append(f"- {p['token']} ({p['chain']}, {p['sector']}, {p['estrategia']}, clase {p['clase']}) PnL ${p['realized_pnl']:+.3f} · {p.get('exit_reason','')}")
    informe = "\n".join(L)
    with open(os.path.join(D, "informe_final.md"), "w", encoding="utf-8") as f:
        f.write(informe + "\n")
    print(informe)
    print(f"\n(Informe guardado en {os.path.join(D, 'informe_final.md')})")
    print("CAMBIOS=" + ("si" if filas else "no"))


P_NOMBRE = ["agresivo"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perfil", default="normal", choices=list(PERFILES))
    ap.add_argument("--final", action="store_true")
    ap.add_argument("--precios", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="ronda completa sin guardar estado ni abrir nada (prueba de la puerta)")
    ap.add_argument("--sin-bucle", action="store_true", help="no ejecutar el bucle scalping dentro del job")
    args = ap.parse_args()
    t_inicio = time.time()
    P_NOMBRE[0] = args.perfil
    P, D = PERFILES[args.perfil], DIRS[args.perfil]
    os.makedirs(D, exist_ok=True)
    semilla = os.path.join(os.path.dirname(os.path.abspath(__file__)), "semilla")
    if os.path.isdir(semilla):   # primera ejecución en una rama de estado vacía: copia archivos base (wallets, muestras)
        import shutil
        for fn in os.listdir(semilla):
            if not os.path.exists(os.path.join(D, fn)):
                shutil.copy(os.path.join(semilla, fn), os.path.join(D, fn))
    lockf = open(os.path.join(D, ".ronda.lock"), "w")
    try:
        fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("Mesa CEO v2: ya hay una ronda en curso; esta se omite.\nCAMBIOS=no")
        return
    if args.final:
        final(args.perfil, D, P, args)
    elif args.precios:
        precios(args.perfil, D, P)
    else:
        ronda(args.perfil, D, P, args)
        if not args.dry_run and not args.sin_bucle and os.environ.get("MESA_BUCLE", "1") != "0":
            try:
                bucle_scalping(args.perfil, D, P, t_inicio)
            except Exception as e:
                print(f"Bucle scalping: error {type(e).__name__}: {e}")




# ---------------------------------------------------------------- bucle scalping dentro del job (GitHub Actions)
def _entradas_scalping(state, D, P, now, rnd, t0, hard_end=None):
    """Busca nuevas entradas de scalping (Cazador -> Guardián -> señales 1m -> costos reales -> puntaje/Tesorero/Ejecutor).
    Devuelve (abiertas, rechazos, razones)."""
    abiertas, rechazos, razones = [], [], {}
    if state.get("pausa") or state.get("stop_total"):
        return abiertas, rechazos, razones
    vet = {k for k, v in state["vetados"].items() if (datos.parse_iso(v["hasta"]) or now) > now}
    if guardian_aprueba("REJECTED"):
        vet = set()   # papel: lista negra del Guardián = solo advertencia
    tenidos = {p["contract"].lower() for p in state["open_positions"]}
    cds = {k: v for k, v in state["cooldowns"].items() if (datos.parse_iso(v) or now) > now}
    dl = time.time() + 40 if not hard_end else min(time.time() + 40, hard_end - 10)
    cands, info = cazador.explorar(state, P, rnd, now, deadline=dl)
    prio, reserva, rech, razones, _ = cazador.seleccionar(cands, state, P, rnd, now, tenidos, set(cds), vet)
    operativa.RONDA["candidatos"].extend(cands)
    checks = 0
    for c in list(prio) + list(reserva):
        if checks >= P["max_guardian"] or len(state["open_positions"]) >= LIMITES["max_posiciones"]:
            break
        checks += 1
        g = guardian.revisar(c, P, state["cache_guardian"], now.timestamp())
        c["guardian"] = g
        if not guardian_aprueba(g.get("veredicto")):
            continue
        c["inv"] = investigador.investigar(c, P, state["cache_inv"], now, now.timestamp())
        c["sector"] = (c.get("inv") or {}).get("sector") or c.get("sector") or "desconocido"
        monto_eval = gobierno.tamano_compuesto(state) if gobierno.compuesto_aplica() else min(LIMITES["max_por_operacion_usd"], max(1.0, state.get("cash", 0.0) - 0.05))
        ev = scalping.evaluar(c, monto_eval, now.timestamp())
        if not ev["ok"]:
            continue
        if tz.permitido(state, P, c, c["sector"], c.get("narrativa")):
            continue
        plan = ev["plan"]
        c["plan"] = plan
        c["costos_scalp"] = {k: v for k, v in (ev["costos"] or {}).items() if k not in ("qc", "qv")}
        c["senales_scalp"] = ev["senales"]
        cst = costos.estimar(c, monto_eval, plan["atr_pct"], g["buy_tax"], g["sell_tax"])
        size, _ = tz.dimensionar(state, P, "B", plan, cst)
        if size <= 0:
            size = monto_eval
        if gobierno.compuesto_aplica():
            size = gobierno.tamano_compuesto(state)
        pos, fallo = tz.abrir(state, P, c, plan, "B", size, cst, now, rnd, g, c["inv"], c["sector"], c.get("narrativa"), None)
        if pos and not fallo:
            abiertas.append(pos)
            mesa._persistir()
    if not abiertas:
        debida, _ = operativa.forzada_debida(state, now)
        if debida:
            try:
                ab_f, rech_f = _entrada_forzada(state, P, now, rnd, cands, presupuesto_s=max(10, min(70, (hard_end or time.time() + 70) - time.time())))
            except Exception as e:
                ab_f, rech_f = [], [f"error {type(e).__name__}: {e}"]
            abiertas += ab_f
            rechazos += rech_f
            state["ultima_forzada"] = {"hora_lima": lima(now), "abrio": [p["token"] for p in ab_f], "rechazos": rech_f[:6]}
            if not ab_f:
                print(f"  [forzada] sin entrada: {'; '.join(rech_f[:4]) or 'sin candidatos válidos'}")
    return abiertas, rechazos, razones


def _entrada_forzada(state, P, now, rnd, cands, max_eval=3, max_guardian=14, presupuesto_s=70):
    """PAPEL: abre la mejor candidata disponible aunque los filtros de señal la rechacen. Sigue exigiendo: liquidez >= mínimo
    forzado, sin peligro duro del Guardián (honeypot/mint/freeze/sin ventas/sin datos), cotización REAL de Jupiter de compra
    y venta, y las reglas duras del Ejecutor ($15, $5, 3 posiciones, equity stop $10). Rankea por puntaje 0-100."""
    ab, rech = [], []
    liq_min = SCALPING["liquidez_min_forzada_usd"]
    Pf = dict(P, min_liq=liq_min)
    vet = {k for k, v in state["vetados"].items() if (datos.parse_iso(v["hasta"]) or now) > now}
    if guardian_aprueba("REJECTED"):
        vet = set()
    tenidos = {p["contract"].lower() for p in state["open_positions"]}
    pool = []
    for c in cands:
        if c.get("chain") != "solana" or not c.get("price") or (c.get("liquidity") or 0) < liq_min:
            continue
        k = (c.get("contract") or "").lower()
        if not k or k in tenidos or k in vet:
            continue
        c["sector"] = cazador.sector_previo(c, now)
        c["narrativa"] = cazador.narrativa(c)
        try:
            c["score_cazador"], c["motivo_cazador"] = cazador.nota(c, now)
        except Exception:
            c["score_cazador"], c["motivo_cazador"] = 0.0, ""
        pool.append(c)
    pool.sort(key=lambda c: c["score_cazador"], reverse=True)
    cache_f = state.setdefault("cache_guardian_forzado", {})   # caché aparte: el veto por liquidez normal no debe tapar los chequeos duros
    monto_eval = gobierno.tamano_compuesto(state) if gobierno.compuesto_aplica() else min(LIMITES["max_por_operacion_usd"], max(1.0, state.get("cash", 0.0) - 0.05))
    t_fin = time.time() + presupuesto_s
    listos, g_checks, i = [], 0, 0
    while i < len(pool) and g_checks < max_guardian and time.time() < t_fin and not ab:
        while i < len(pool) and g_checks < max_guardian and len(listos) < max_eval and time.time() < t_fin:
            c = pool[i]; i += 1
            g_checks += 1
            g = guardian.revisar(c, Pf, cache_f, now.timestamp())
            c["guardian"] = g
            pd = None if guardian_aprueba(g.get("veredicto")) else operativa.peligro_duro(g)   # papel: Guardián solo advierte
            if pd:
                rech.append(f"{c['token']}: {pd[:80]}")
                continue
            c["inv"] = investigador.investigar(c, P, state["cache_inv"], now, now.timestamp())
            c["sector"] = (c.get("inv") or {}).get("sector") or c.get("sector") or "desconocido"
            ev = scalping.evaluar(c, monto_eval, now.timestamp(), forzada=True)
            if not ev["ok"]:
                rech.append(f"{c['token']}: {(ev['motivos'] or ['?'])[0][:80]}")
                continue
            c["plan"] = ev["plan"]
            c["costos_scalp"] = {k: v for k, v in (ev["costos"] or {}).items() if k not in ("qc", "qv")}
            c["senales_scalp"] = ev["senales"]
            score, _ = gobierno.puntaje(c, ev["plan"])
            listos.append((score, c, ev, g))
        listos.sort(key=lambda t: t[0], reverse=True)
        for score, c, ev, g in listos:
            plan = ev["plan"]
            cst = costos.estimar(c, monto_eval, plan["atr_pct"], g["buy_tax"], g["sell_tax"])
            pos, fallo = tz.abrir(state, P, c, plan, "B", monto_eval, cst, now, rnd, g, c["inv"], c["sector"], c.get("narrativa"), None, forzada=True)
            if pos and not fallo:
                pos["filtros_ignorados_forzada"] = ev.get("filtros_ignorados") or []
                ab.append(pos)
                mesa._persistir()
                break
            rech.append(f"{c['token']}: {(fallo or {}).get('motivo', '?')[:100]}")
        listos = []
    return ab, rech


def bucle_scalping(perfil, D, P, t_inicio):
    """Tras la ronda normal, sigue vivo hasta SCALPING['bucle_max_s'] desde el inicio del job: revisa posiciones abiertas
    cada SCALPING['bucle_intervalo_s'] con cotizaciones nuevas de Jupiter y cierra por objetivo neto/stop/invalidación/5 min.
    Busca nuevas entradas como mucho cada SCALPING['bucle_entradas_cada_s']. Guarda el estado tras cada acción."""
    fin = t_inicio + SCALPING["bucle_max_s"]
    ciclos, cerradas_tot, abiertas_tot = 0, [], []
    hard_end = fin + 25          # tope duro para trabajo ya iniciado (el job tiene 8 min en total)
    diag = {"ciclos": 0, "busquedas_entradas": 0, "error": None}
    ult_entradas = time.time() - SCALPING["bucle_entradas_cada_s"]   # primera búsqueda de entradas nada más empezar el bucle
    primera = True
    while time.time() + (0 if primera else SCALPING["bucle_intervalo_s"]) < fin:
        if not primera:
            time.sleep(SCALPING["bucle_intervalo_s"])
        primera = False
        ciclos += 1
        now = now_utc()
        state = load_json(os.path.join(D, "estado.json"), None)
        if not state:
            break
        rnd = state["rounds"]
        cambios = False
        if state["open_positions"]:
            filas, cerradas, parciales, fallos, _ = revisar_abiertas(state, P, now, rnd, False)
            if filas or fallos:          # incluye ventas fallidas / ATASCADA: se persiste siempre
                cambios = True
                cerradas_tot += cerradas
                append_csv(os.path.join(D, "journal.csv"), JOURNAL_COLS, filas)
                for t, pnl, mot in cerradas:
                    print(f"  [bucle {hhmm(now)}] CERRÓ {t} · P&L neto ${pnl:+.4f} · {mot}")
        if time.time() - ult_entradas >= SCALPING["bucle_entradas_cada_s"] and len(state["open_positions"]) < LIMITES["max_posiciones"]:
            ult_entradas = time.time()
            diag["busquedas_entradas"] += 1
            try:
                ab, _, _ = _entradas_scalping(state, D, P, now, rnd, t_inicio, hard_end=hard_end)
            except Exception as e:
                ab = []
                diag["error"] = f"{type(e).__name__}: {e}"[:200]
                print(f"  [bucle] entradas: error {type(e).__name__}: {e}")
            if (state.get("ultima_forzada") or {}).get("hora_lima") == lima(now):
                cambios = True          # se guarda el intento forzado (también si no abrió) para que el dashboard lo muestre
            if ab:
                cambios = True
                abiertas_tot += ab
                for p in ab:
                    print(f"  [bucle {hhmm(now)}] ABRIÓ {p['token']} · ${p['size_usd']:.2f} · objetivo neto ${p.get('objetivo_neto_usd', 0):.4f}")
        if cambios:
            gobierno.chequear_paros(state, tz.equity(state))
            save_json(os.path.join(D, "estado.json"), state)
            try:
                dashboard.generar(state, D, {"errores": []})
            except Exception as e:
                print(f"  [bucle] dashboard: {type(e).__name__}: {e}")
    diag["ciclos"] = ciclos
    try:   # diagnóstico visible en el dashboard: el bucle corrió, cuántas búsquedas de entradas hizo y si hubo error
        state = load_json(os.path.join(D, "estado.json"), None)
        if state:
            diag["hora_lima"] = lima(now_utc())
            state["bucle_diag"] = diag
            save_json(os.path.join(D, "estado.json"), state)
            dashboard.generar(state, D, {"errores": []})
    except Exception as e:
        print(f"  [bucle] diagnóstico: {type(e).__name__}: {e}")
    print(f"Bucle scalping: {ciclos} revisiones · cerró {len(cerradas_tot)} · abrió {len(abiertas_tot)} · "
          f"duración total del job {time.time() - t_inicio:.0f}s")
    return abiertas_tot, cerradas_tot


if __name__ == "__main__":
    main()
