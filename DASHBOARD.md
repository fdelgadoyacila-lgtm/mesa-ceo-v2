# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-10 07:31 (hora de Lima) · ronda 214 · última ronda procesada 214

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $11.008** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $6.586
- Reserva SOL: 0.03 SOL ≈ $1.798
- Posiciones (valor conservador): $2.623

## P&L y riesgo
- Hoy: realizado $-4.361 · operaciones 73 (sin límite diario) · fallidas 0
- Total realizado: **$-3.777** · no realizado: **$-0.151**
- Bloqueo de pérdida diaria: DESACTIVADO en papel (Fabian 2026-12-10) · STOP TOTAL si patrimonio ≤ $10
- Entradas forzadas (papel): si pasan 5 min sin abrir posición y hay cupo, se abre la mejor candidata con cotización real de compra y venta · última entrada: 07:29:12 (Lima)
- Bucle del job: 2026-12-10 07:31:13 · 1 revisiones · 1 búsquedas de entradas · error: ninguno
- Último intento forzado: 2026-12-10 07:22:19 · sin entrada · HYPNOTOAD: NO TRADE: API caída: Jupiter no dio precio
- Drawdown máx: 31.4% · actual 31.4%
- Operaciones cerradas: 46 · ganadoras 9 · perdedoras 37 · órdenes fallidas/expiradas 1

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.04187 |
| Priority fee | 0.86598 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 2.00110 |
| Apertura de cuenta de token (renta) | 5.77479 |
| Renta recuperada al cerrar cuenta | 5.65271 |
| **Total entrada** | 7.35156 |
| **Total salida** | -4.32053 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (46 cerradas): $-47.017 · mantener SOL (sobre $15): $-0.520 (SOL $62.07 → $59.92)

## Posiciones abiertas
| Token | Costo $ | Valor venta Jupiter $ | P&L neto | Tiempo abierta | Máx | Stop pre-compra | Objetivo neto $ | Liquidez | Estado |
|---|---|---|---|---|---|---|---|---|---|
| TWO | 2.774 | 0.000 | +0.00% | 2.0 min | 5 min | 0.00201103 (-5.0%) | 0.0231 | $114,805 | ok |

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
| Token | Abierta (Lima) | Cerrada (Lima) | Duración | P&L neto $ | Costos pagados $ | Motivo de salida | Modo |
|---|---|---|---|---|---|---|---|
| QEPE | 07:13:27 | 07:22:19 | 8.9 min | -0.2935 | 0.1468 | stop pre-compra: precio ejecutable 0.000631219 <= stop 0.000656846 | PAPEL (fill simulado con cotización real de Jupiter) |
| Cupsey | 07:04:40 | 07:09:54 | 5.2 min | +0.0961 | 0.1399 | objetivo neto alcanzado: P&L neto $+0.0893 >= objetivo neto $0.0050 | PAPEL (fill simulado con cotización real de Jupiter) |
| Punch | 06:56:33 | 06:58:28 | 1.9 min | -0.2153 | 0.1471 | stop pre-compra: precio ejecutable 0.000525972 <= stop 0.00053298 | PAPEL (fill simulado con cotización real de Jupiter) |
| RUMORS | 06:50:00 | 06:56:33 | 6.6 min | -0.0916 | 0.1453 | tiempo máximo 5 min (6.6 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| LDR | 06:41:42 | 06:50:00 | 8.3 min | +0.0248 | 0.1470 | tiempo máximo 5 min (8.3 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| mihao | 06:41:42 | 06:50:00 | 8.3 min | -0.0345 | 0.1470 | tiempo máximo 5 min (8.3 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| USELESS | 06:35:01 | 06:41:42 | 6.7 min | -0.0449 | 0.1470 | tiempo máximo 5 min (6.7 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| PINO | 06:35:01 | 06:38:04 | 3.0 min | -0.0528 | 0.1427 | stop pre-compra -1.5%: P&L neto -1.54% | PAPEL (fill simulado con cotización real de Jupiter) |
| QEPE (entrada forzada cada 5 min) | 06:12:33 | 06:20:10 | 7.6 min | +0.0669 | 0.1370 | tiempo máximo 5 min (7.6 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| Cupsey | 06:05:33 | 06:12:33 | 7.0 min | -0.0302 | 0.1376 | tiempo máximo 5 min (7.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| STONK | 05:58:33 | 06:05:33 | 7.0 min | -0.0086 | 0.1248 | tiempo máximo 5 min (7.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| FUNNY | 05:51:02 | 05:54:33 | 3.5 min | -0.0796 | 0.1464 | stop pre-compra -1.5%: P&L neto -2.15% | PAPEL (fill simulado con cotización real de Jupiter) |
| TWO | 05:51:02 | 05:54:33 | 3.5 min | -0.1487 | 0.1364 | stop pre-compra: precio ejecutable 0.00224998 <= stop 0.00232829 | PAPEL (fill simulado con cotización real de Jupiter) |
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

## Criptomonedas operadas y capital invertido
- **Capital invertido ahora: $2.774** en 1 posición(es) · disponible en USDC: $6.586
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| mihao (`4CxjZy…`) | memecoin | 4 | 4 | 16.850 | 16.962 |
| TWO (`7jHGjf…`) | memecoin | 5 | 4 | 15.320 | 13.281 |
| QEPE (`A5uLjx…`) | desconocida | 4 | 4 | 14.690 | 14.234 |
| Punch (`NV2RYH…`) | memecoin | 3 | 3 | 12.930 | 12.101 |
| TripleT (`J8PSdN…`) | memecoin | 3 | 3 | 12.560 | 12.494 |
| STONK (`6GmAFS…`) | desconocida | 3 | 3 | 12.280 | 12.271 |
| PINO (`6d9fD5…`) | memecoin | 3 | 3 | 11.090 | 11.031 |
| CATE (`Ai66LH…`) | memecoin | 2 | 2 | 9.340 | 9.287 |
| JOSE (`nHNRQx…`) | desconocida | 2 | 2 | 9.040 | 9.650 |
| Fartcoin (`9BB6NF…`) | memecoin | 2 | 2 | 7.900 | 7.906 |
| USELESS (`Dz9mQ9…`) | consolidado | 2 | 2 | 7.730 | 7.685 |
| FUNNY (`GVzhPx…`) | memecoin | 2 | 2 | 6.450 | 6.324 |
| Cupsey (`8nLYWB…`) | memecoin | 2 | 2 | 6.300 | 6.400 |
| LDR (`63SErN…`) | memecoin | 2 | 2 | 6.230 | 6.146 |
| RUMORS (`CV8u67…`) | memecoin | 2 | 2 | 6.180 | 5.986 |
| Miharu (`FPGBFN…`) | memecoin | 1 | 1 | 5.000 | 3.534 |
| VINE (`6AJcP7…`) | memecoin | 1 | 1 | 4.720 | 4.676 |
| GROKAMI (`AUpmNm…`) | ia | 1 | 1 | 4.530 | 4.171 |
| SI (`DEW9dS…`) | desconocida | 1 | 1 | 4.240 | 4.129 |
| Clownflare (`8Tb6Gx…`) | memecoin | 1 | 1 | 3.350 | 3.181 |
| LIANG (`h649hR…`) | memecoin | 1 | 1 | 2.840 | 2.601 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 86, desconocida 26, consolidado 4, ia 1, gaming 1

## Candidatos de la ronda
ninguno

## Veredictos del Guardián
- Fartcoin: **CLEARED** — sin riesgos críticos
- FUNNY: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- CATE: **CLEARED** — sin riesgos críticos
- SI: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- TWO: **CLEARED** — sin riesgos críticos

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
- TWO: **COMPRA $2.64 (papel)** — puntaje 81.5

## Rechazos de hoy por motivo
- liquidez: 3140
- mcap: 308
- volumen: 236
- sin_precio: 53
- veto:concentracion: 13
- veto:clusters: 6
- scalping:sin_velas_1m: 6
- actividad: 5
- veto:lp_libre: 4
- scalping:volumen: 2
- veto:mint: 2
- veto:clusters_mod: 1
- scalping:no_cubre_costos: 1
- veto:sin_ventas: 1

## Alertas de la ronda
- **COMPRA EJECUTADA (papel)** — TWO `7jHGjfwer6d7eMjvPuHJdxpRxsQk7TDZ7BxVyHEFpump` · $2.64 USDC · 1247.302029 tokens · costos $0.1344 · puntaje 81.5 · Guardián CLEARED · categoría memecoin
