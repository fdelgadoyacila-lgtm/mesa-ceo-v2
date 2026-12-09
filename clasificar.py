"""Clasificación A (fuerte) / B (moderada, menos tamaño) / C (descartada). No exige todos los filtros a la vez."""
import costos


def rr_neto(plan, costo_pct):
    t, s = plan["target_pct"], plan["stop_pct"]
    return (t - costo_pct) / (s + costo_pct)


def clasificar(c, guard, inv, nota_sent, plan, cst, P, relax):
    """Devuelve (clase, motivos, rr_neto). Los vetos de seguridad son siempre C."""
    if guard["resultado"] == "VETO":
        return "C", ["veto Guardián: " + guard["resumen"]], None
    if plan is None:
        return "C", ["ninguna estrategia aplica con los datos técnicos actuales"], None
    costo = cst["total_pct"]
    rr = rr_neto(plan, costo)
    max_costo = P["max_costo"] + 0.005 * min(relax, 3)
    if plan["target_pct"] - costo <= 0:
        return "C", [f"expectativa neta negativa: objetivo {plan['target_pct']:.1%} < costos {costo:.1%}"], rr
    if costo > max_costo:
        return "C", [f"costo de ida y vuelta {costo:.1%} > {max_costo:.1%} (gas+slippage)"], rr
    rrB = max(0.8, P["rr_B"] - 0.1 * relax)
    scoreB = max(4.0, P["score_B"] - 0.5 * relax)
    score = plan["score"] + (1.0 if (nota_sent or 0) >= 7 else 0.0)
    flags = [f["txt"] for f in guard["flags"] if f["sev"] == "mod"] + list(inv["flags"])
    motivos = []
    if guard.get("riesgo_venta"):
        motivos.append("riesgo de venta (impuesto/cooldown)")
    if nota_sent is not None and nota_sent <= 3:
        motivos.append(f"sentimiento flojo ({nota_sent:.1f})")
    es_A = (rr >= P["rr_A"] and score >= P["score_A"] and not flags and not motivos
            and (c.get("liquidity") or 0) >= 3 * P["min_liq"])
    if es_A:
        return "A", [f"R/R neto {rr:.2f}, score {score:.1f}, sin alertas"], rr
    if rr >= rrB and score >= scoreB and len(flags) <= 3:
        why = [f"R/R neto {rr:.2f}", f"score {score:.1f}"] + motivos + flags[:3]
        return "B", why, rr
    return "C", [f"expectativa débil: R/R neto {rr:.2f} (mín {rrB:.2f}) o score {score:.1f} (mín {scoreB:.1f}); alertas {len(flags)}"], rr
