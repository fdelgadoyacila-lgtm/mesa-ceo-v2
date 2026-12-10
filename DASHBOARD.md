# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-10 04:56 (hora de Lima) · ronda 193 · última ronda procesada 193

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $13.850** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $3.742
- Reserva SOL: 0.03 SOL ≈ $1.793
- Posiciones (valor conservador): $8.314

## P&L y riesgo
- Hoy: realizado $-1.202 · operaciones 32 (sin límite diario) · fallidas 0
- Total realizado: **$-0.618** · no realizado: **$-0.463**
- Bloqueo de pérdida diaria: DESACTIVADO en papel (Fabian 2026-12-10) · STOP TOTAL si patrimonio ≤ $10
- Entradas forzadas (papel): si pasan 5 min sin abrir posición y hay cupo, se abre la mejor candidata con cotización real de compra y venta · última entrada: 04:54:09 (Lima)
- Bucle del job: 2026-12-10 04:56:26 · 1 revisiones · 1 búsquedas de entradas · error: ninguno
- Último intento forzado: 2026-12-10 04:39:35 · sin entrada · NEURABRAIN: NO TRADE: datos en conflicto: Jupiter $1.34471e-05 vs DEX $5.64039e-06 (138%)
- Drawdown máx: 15.4% · actual 15.4%
- Operaciones cerradas: 25 · ganadoras 5 · perdedoras 20 · órdenes fallidas/expiradas 1

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.02334 |
| Priority fee | 0.47243 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 1.17207 |
| Apertura de cuenta de token (renta) | 3.33701 |
| Renta recuperada al cerrar cuenta | 3.09381 |
| **Total entrada** | 4.31219 |
| **Total salida** | -2.40115 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (25 cerradas): $-29.296 · mantener SOL (sobre $15): $-0.596 (SOL $62.07 → $59.61)

## Posiciones abiertas
| Token | Costo $ | Valor venta Jupiter $ | P&L neto | Tiempo abierta | Máx | Stop pre-compra | Objetivo neto $ | Liquidez | Estado |
|---|---|---|---|---|---|---|---|---|---|
| mihao | 4.424 | 0.000 | +0.00% | 2.3 min | 5 min | 0.00251998 (-1.5%) | 0.0574 | $195,439 | ok |
| QEPE | 4.354 | 0.000 | +0.00% | 2.3 min | 5 min | 0.000440143 (-2.9%) | 0.0874 | $79,575 | ok |

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
| Token | Abierta (Lima) | Cerrada (Lima) | Duración | P&L neto $ | Costos pagados $ | Motivo de salida | Modo |
|---|---|---|---|---|---|---|---|
| TWO | 04:47:08 | 04:54:09 | 7.0 min | +0.4031 | 0.1466 | objetivo neto alcanzado: P&L neto $+0.4034 >= objetivo neto $0.0517 | PAPEL (fill simulado con cotización real de Jupiter) |
| STONK | 04:32:48 | 04:39:35 | 6.8 min | -0.0164 | 0.1278 | tiempo máximo 5 min (6.8 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| LIANG | 04:25:18 | 04:29:12 | 3.9 min | -0.2565 | 0.1388 | stop pre-compra: precio ejecutable 0.000110897 <= stop 0.000115121 | PAPEL (fill simulado con cotización real de Jupiter) |
| FUNNY | 04:18:29 | 04:25:18 | 6.8 min | -0.0766 | 0.1270 | tiempo máximo 5 min (6.8 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| LDR | 04:18:29 | 04:25:18 | 6.8 min | -0.1587 | 0.1465 | stop pre-compra -5.0%: P&L neto -5.42% | PAPEL (fill simulado con cotización real de Jupiter) |
| Fartcoin | 04:11:25 | 04:18:29 | 7.1 min | -0.0289 | 0.1463 | tiempo máximo 5 min (7.1 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| JOSE | 04:11:25 | 04:15:03 | 3.6 min | -0.1699 | 0.1464 | stop pre-compra -3.2%: P&L neto -3.75% | PAPEL (fill simulado con cotización real de Jupiter) |
| Punch | 04:04:46 | 04:08:05 | 3.3 min | -0.1217 | 0.1462 | stop pre-compra -1.5%: P&L neto -2.64% | PAPEL (fill simulado con cotización real de Jupiter) |
| GROKAMI | 04:04:46 | 04:08:05 | 3.3 min | -0.3700 | 0.1330 | stop pre-compra: precio ejecutable 7.6181e-05 <= stop 7.86175e-05 | PAPEL (fill simulado con cotización real de Jupiter) |
| PINO | 03:57:55 | 04:04:46 | 6.9 min | +0.0173 | 0.1462 | tiempo máximo 5 min (6.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| CATE | 03:57:55 | 04:04:46 | 6.9 min | -0.0335 | 0.1260 | tiempo máximo 5 min (6.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| mihao | 03:50:53 | 03:57:55 | 7.0 min | -0.0693 | 0.1309 | tiempo máximo 5 min (7.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| QEPE | 03:44:07 | 03:50:53 | 6.8 min | -0.0892 | 0.1355 | tiempo máximo 5 min (6.8 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| RUMORS | 03:36:55 | 03:44:07 | 7.2 min | -0.1507 | 0.1473 | tiempo máximo 5 min (7.2 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| TripleT | 03:36:55 | 03:40:08 | 3.2 min | -0.0807 | 0.1472 | stop pre-compra -1.5%: P&L neto -1.70% | PAPEL (fill simulado con cotización real de Jupiter) |
| TripleT | 19:02:10 | 19:10:12 | 8.0 min | -0.0775 | 0.1517 | tiempo máximo 5 min (8.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| VINE | 18:49:27 | 18:57:33 | 8.1 min | -0.0602 | 0.1434 | tiempo máximo 5 min (8.1 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| Clownflare | 18:34:03 | 18:37:24 | 3.3 min | -0.1948 | 0.1527 | stop pre-compra -5.0%: P&L neto -5.58% | PAPEL (fill simulado con cotización real de Jupiter) |
| CATE | 18:18:08 | 18:26:03 | 7.9 min | -0.0502 | 0.1522 | tiempo máximo 5 min (7.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| TWO | 18:18:08 | 18:22:01 | 3.9 min | -0.2851 | 0.1521 | stop pre-compra -5.0%: P&L neto -5.69% | PAPEL (fill simulado con cotización real de Jupiter) |
| STONK | 17:45:10 | 17:54:03 | 8.9 min | -0.0078 | 0.1414 | tiempo máximo 5 min (8.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| JOSE | 17:45:10 | 17:54:03 | 8.9 min | +0.7444 | 0.1381 | objetivo neto alcanzado: P&L neto $+0.7475 >= objetivo neto $0.1088 | PAPEL (fill simulado con cotización real de Jupiter) |
| TripleT | 17:33:10 | 17:41:04 | 7.9 min | +0.0163 | 0.1528 | tiempo máximo 5 min (7.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| TWO | 17:21:03 | 17:29:04 | 8.0 min | +0.5406 | 0.1525 | objetivo neto alcanzado: P&L neto $+0.5409 >= objetivo neto $0.0327 | PAPEL (fill simulado con cotización real de Jupiter) |
| mihao | 16:58:25 | 17:06:25 | 8.0 min | -0.0421 | 0.1363 | tiempo máximo 5 min (8.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |

## Criptomonedas operadas y capital invertido
- **Capital invertido ahora: $8.778** en 2 posición(es) · disponible en USDC: $3.742
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| mihao (`4CxjZy…`) | memecoin | 3 | 2 | 13.350 | 8.968 |
| TripleT (`J8PSdN…`) | memecoin | 3 | 3 | 12.560 | 12.494 |
| TWO (`7jHGjf…`) | memecoin | 3 | 3 | 10.860 | 11.595 |
| CATE (`Ai66LH…`) | memecoin | 2 | 2 | 9.340 | 9.287 |
| JOSE (`nHNRQx…`) | desconocida | 2 | 2 | 9.040 | 9.650 |
| STONK (`6GmAFS…`) | desconocida | 2 | 2 | 8.760 | 8.757 |
| QEPE (`A5uLjx…`) | desconocida | 2 | 1 | 7.000 | 2.704 |
| VINE (`6AJcP7…`) | memecoin | 1 | 1 | 4.720 | 4.676 |
| GROKAMI (`AUpmNm…`) | ia | 1 | 1 | 4.530 | 4.171 |
| Punch (`NV2RYH…`) | memecoin | 1 | 1 | 4.460 | 4.363 |
| Fartcoin (`9BB6NF…`) | memecoin | 1 | 1 | 4.310 | 4.306 |
| Clownflare (`8Tb6Gx…`) | memecoin | 1 | 1 | 3.350 | 3.181 |
| RUMORS (`CV8u67…`) | memecoin | 1 | 1 | 3.330 | 3.204 |
| PINO (`6d9fD5…`) | memecoin | 1 | 1 | 3.280 | 3.322 |
| FUNNY (`GVzhPx…`) | memecoin | 1 | 1 | 2.890 | 2.819 |
| LIANG (`h649hR…`) | memecoin | 1 | 1 | 2.840 | 2.601 |
| LDR (`63SErN…`) | memecoin | 1 | 1 | 2.790 | 2.656 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 92, desconocida 29, consolidado 6, ia 2, gaming 1

## Candidatos de la ronda
ninguno

## Veredictos del Guardián
- Jacky Lian: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod, lp_libre, rugcheck_score_mod, rc_riesgo, rc_riesgo)
- OPCAT: **CLEARED** — sin riesgos críticos
- JOB: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- PINO: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- SHRINCS: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
- mihao: **COMPRA $4.29 (papel)** — puntaje 76.0
- QEPE: **COMPRA $4.22 (papel)** — puntaje 86.2

## Rechazos de hoy por motivo
- liquidez: 2353
- mcap: 239
- volumen: 183
- sin_precio: 38
- veto:concentracion: 12
- scalping:sin_velas_1m: 6
- veto:clusters: 5
- veto:lp_libre: 4
- actividad: 3
- scalping:volumen: 2
- veto:mint: 2
- veto:clusters_mod: 1
- scalping:no_cubre_costos: 1
- veto:sin_ventas: 1

## Alertas de la ronda
- **VENTA EJECUTADA (papel)** — TWO `7jHGjfwer6d7eMjvPuHJdxpRxsQk7TDZ7BxVyHEFpump` · recibido neto $2.6172 · P&L neto $+0.4031 · motivo: objetivo neto alcanzado: P&L neto $+0.4034 >= objetivo neto $0.0517
- **COMPRA EJECUTADA (papel)** — mihao `4CxjZyMNoF1p6eXHXHv1TWpS2X47CuUmLwtGe18spump` · $4.29 USDC · 1670.299930 tokens · costos $0.1339 · puntaje 76.0 · Guardián CLEARED · categoría memecoin
- **COMPRA EJECUTADA (papel)** — QEPE `A5uLjxNRJEJeR7gUGYGJJePXkFC6Wijq7neJnh3s5AaL` · $4.22 USDC · 9233.168573 tokens · costos $0.1338 · puntaje 86.2 · Guardián CHALLENGED · categoría desconocida
