# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-10 05:53 (hora de Lima) · ronda 201 · última ronda procesada 201

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $11.665** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $4.535
- Reserva SOL: 0.03 SOL ≈ $1.789
- Posiciones (valor conservador): $5.341

## P&L y riesgo
- Hoy: realizado $-3.549 · operaciones 48 (sin límite diario) · fallidas 0
- Total realizado: **$-2.965** · no realizado: **$-0.296**
- Bloqueo de pérdida diaria: DESACTIVADO en papel (Fabian 2026-12-10) · STOP TOTAL si patrimonio ≤ $10
- Entradas forzadas (papel): si pasan 5 min sin abrir posición y hay cupo, se abre la mejor candidata con cotización real de compra y venta · última entrada: 05:51:02 (Lima)
- Bucle del job: 2026-12-10 05:53:36 · 1 revisiones · 1 búsquedas de entradas · error: ninguno
- Último intento forzado: 2026-12-10 05:36:59 · sin entrada · TWO: NO TRADE: datos en conflicto: Jupiter $1.90264e-05 vs DEX $1.39202e-05 (37%)
- Drawdown máx: 27.2% · actual 27.2%
- Operaciones cerradas: 33 · ganadoras 6 · perdedoras 27 · órdenes fallidas/expiradas 1

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.03050 |
| Priority fee | 0.62041 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 1.40953 |
| Apertura de cuenta de token (renta) | 4.31014 |
| Renta recuperada al cerrar cuenta | 4.06682 |
| **Total entrada** | 5.47621 |
| **Total salida** | -3.17245 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (33 cerradas): $-43.520 · mantener SOL (sobre $15): $-0.579 (SOL $62.07 → $59.68)

## Posiciones abiertas
| Token | Costo $ | Valor venta Jupiter $ | P&L neto | Tiempo abierta | Máx | Stop pre-compra | Objetivo neto $ | Liquidez | Estado |
|---|---|---|---|---|---|---|---|---|---|
| TWO | 1.944 | 0.000 | +0.00% | 2.6 min | 5 min | 0.00232829 (-4.0%) | 0.0406 | $125,059 | ok |
| FUNNY | 3.694 | 0.000 | +0.00% | 2.6 min | 5 min | 0.00035387 (-1.5%) | 0.1422 | $38,308 | ok |

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
| Token | Abierta (Lima) | Cerrada (Lima) | Duración | P&L neto $ | Costos pagados $ | Motivo de salida | Modo |
|---|---|---|---|---|---|---|---|
| Fartcoin | 05:44:03 | 05:51:02 | 7.0 min | -0.0142 | 0.1463 | tiempo máximo 5 min (7.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| Miharu (entrada forzada cada 5 min) | 05:29:11 | 05:33:08 | 3.9 min | -1.4822 | 0.1377 | stop pre-compra: precio ejecutable 6.2859e-06 <= stop 8.85111e-06 | PAPEL (fill simulado con cotización real de Jupiter) |
| Punch (entrada forzada cada 5 min) | 05:21:55 | 05:25:27 | 3.5 min | -0.5663 | 0.1465 | stop pre-compra: precio ejecutable 0.000517128 <= stop 0.000570585 | PAPEL (fill simulado con cotización real de Jupiter) |
| SI | 05:15:13 | 05:18:08 | 2.9 min | -0.1121 | 0.1227 | stop pre-compra: precio ejecutable 0.0156669 <= stop 0.0157994 | PAPEL (fill simulado con cotización real de Jupiter) |
| USELESS | 05:08:12 | 05:15:13 | 7.0 min | -0.0502 | 0.1466 | tiempo máximo 5 min (7.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| PINO | 05:01:00 | 05:04:16 | 3.3 min | -0.0941 | 0.1463 | stop pre-compra -1.7%: P&L neto -2.12% | PAPEL (fill simulado con cotización real de Jupiter) |
| QEPE | 04:54:09 | 05:01:00 | 6.9 min | -0.2176 | 0.1463 | stop pre-compra: precio ejecutable 0.000436184 <= stop 0.000440143 | PAPEL (fill simulado con cotización real de Jupiter) |
| mihao | 04:54:09 | 05:01:00 | 6.9 min | +0.1897 | 0.1458 | objetivo neto alcanzado: P&L neto $+0.1893 >= objetivo neto $0.0574 | PAPEL (fill simulado con cotización real de Jupiter) |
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

## Criptomonedas operadas y capital invertido
- **Capital invertido ahora: $5.638** en 2 posición(es) · disponible en USDC: $4.535
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| mihao (`4CxjZy…`) | memecoin | 3 | 3 | 13.350 | 13.472 |
| TWO (`7jHGjf…`) | memecoin | 4 | 3 | 12.680 | 11.595 |
| TripleT (`J8PSdN…`) | memecoin | 3 | 3 | 12.560 | 12.494 |
| Punch (`NV2RYH…`) | memecoin | 2 | 2 | 9.460 | 8.821 |
| CATE (`Ai66LH…`) | memecoin | 2 | 2 | 9.340 | 9.287 |
| JOSE (`nHNRQx…`) | desconocida | 2 | 2 | 9.040 | 9.650 |
| STONK (`6GmAFS…`) | desconocida | 2 | 2 | 8.760 | 8.757 |
| Fartcoin (`9BB6NF…`) | memecoin | 2 | 2 | 7.900 | 7.906 |
| PINO (`6d9fD5…`) | memecoin | 2 | 2 | 7.560 | 7.533 |
| QEPE (`A5uLjx…`) | desconocida | 2 | 2 | 7.000 | 6.731 |
| FUNNY (`GVzhPx…`) | memecoin | 2 | 1 | 6.450 | 2.819 |
| Miharu (`FPGBFN…`) | memecoin | 1 | 1 | 5.000 | 3.534 |
| VINE (`6AJcP7…`) | memecoin | 1 | 1 | 4.720 | 4.676 |
| GROKAMI (`AUpmNm…`) | ia | 1 | 1 | 4.530 | 4.171 |
| USELESS (`Dz9mQ9…`) | consolidado | 1 | 1 | 4.260 | 4.235 |
| SI (`DEW9dS…`) | desconocida | 1 | 1 | 4.240 | 4.129 |
| Clownflare (`8Tb6Gx…`) | memecoin | 1 | 1 | 3.350 | 3.181 |
| RUMORS (`CV8u67…`) | memecoin | 1 | 1 | 3.330 | 3.204 |
| LIANG (`h649hR…`) | memecoin | 1 | 1 | 2.840 | 2.601 |
| LDR (`63SErN…`) | memecoin | 1 | 1 | 2.790 | 2.656 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 75, desconocida 39, consolidado 7, gaming 1

## Candidatos de la ronda
ninguno

## Veredictos del Guardián
Sin revisiones esta ronda.

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
- TWO: **COMPRA $1.82 (papel)** — puntaje 86.5
- FUNNY: **COMPRA $3.56 (papel)** — puntaje 72.0

## Rechazos de hoy por motivo
- liquidez: 2642
- mcap: 269
- volumen: 207
- sin_precio: 44
- veto:concentracion: 12
- scalping:sin_velas_1m: 6
- veto:clusters: 5
- actividad: 4
- veto:lp_libre: 4
- scalping:volumen: 2
- veto:mint: 2
- veto:clusters_mod: 1
- scalping:no_cubre_costos: 1
- veto:sin_ventas: 1

## Alertas de la ronda
- **VENTA EJECUTADA (papel)** — Fartcoin `9BB6NFEcjBCtnNLFko2FqVQBq8HHM13kCyYcdQbgpump` · recibido neto $3.7095 · P&L neto $-0.0142 · motivo: tiempo máximo 5 min (7.0 min desde la entrada): cierre
- **COMPRA EJECUTADA (papel)** — TWO `7jHGjfwer6d7eMjvPuHJdxpRxsQk7TDZ7BxVyHEFpump` · $1.82 USDC · 749.332457 tokens · costos $0.1238 · puntaje 86.5 · Guardián CLEARED · categoría memecoin
- **COMPRA EJECUTADA (papel)** — FUNNY `GVzhPxhxLNBvV7jQJBBa5RvzGexxm6PxcE2NGohLpump` · $3.56 USDC · 9896.146570 tokens · costos $0.1339 · puntaje 72.0 · Guardián CHALLENGED · categoría memecoin
