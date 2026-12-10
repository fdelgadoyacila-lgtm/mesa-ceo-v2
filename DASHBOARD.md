# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-10 12:59 (hora de Lima) · ronda 249 · última ronda procesada 249

## Estado del sistema
- Estado de la mesa: **STOP TOTAL (requiere a Fabian)**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: patrimonio $9.91 <= $10 · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $9.429** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $2.675
- Reserva SOL: 0.03 SOL ≈ $1.776
- Posiciones (valor conservador): $4.978

## P&L y riesgo
- Hoy: realizado $-4.489 · operaciones 80 (sin límite diario) · fallidas 0
- Total realizado: **$-3.905** · no realizado: **$-1.567**
- Bloqueo de pérdida diaria: DESACTIVADO en papel (Fabian 2026-12-10) · STOP TOTAL si patrimonio ≤ $10
- Entradas forzadas (papel): si pasan 5 min sin abrir posición y hay cupo, se abre la mejor candidata con cotización real de compra y venta · última entrada: 07:43:30 (Lima)
- Reglas papel: Guardián solo advierte (no veta ni bloquea) · tiempo máximo 15 min y solo se cierra en ganancia neta (si no, 'esperando positivo') · tamaño de la próxima entrada (interés compuesto): $2.62 (base: ingreso neto de la última cerrada mihao $3.46; topes: USDC disponible y capital libre bajo $15)
- Bucle del job: 2026-12-10 12:59:41 · 10 revisiones · 3 búsquedas de entradas · error: ninguno
- Último intento forzado: 2026-12-10 07:22:19 · sin entrada · HYPNOTOAD: NO TRADE: API caída: Jupiter no dio precio
- Drawdown máx: 42.0% · actual 2.6%
- Operaciones cerradas: 49 · ganadoras 10 · perdedoras 39 · órdenes fallidas/expiradas 1

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.04487 |
| Priority fee | 0.91757 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 2.10940 |
| Apertura de cuenta de token (renta) | 6.26391 |
| Renta recuperada al cerrar cuenta | 6.01923 |
| **Total entrada** | 7.96629 |
| **Total salida** | -4.64976 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (49 cerradas): $-47.143 · mantener SOL (sobre $15): $-0.708 (SOL $62.07 → $59.14)

## Posiciones abiertas
| Token | Costo $ | Valor venta Jupiter $ | P&L neto | Tiempo abierta | Máx | Stop pre-compra | Objetivo neto $ | Liquidez | Estado | Guardián |
|---|---|---|---|---|---|---|---|---|---|---|
| RUMORS | 3.445 | 2.306 | -29.86% | 316.2 min | 15 min | 2.22433e-05 (-1.5%) | 0.0077 | $9,991 | esperando positivo | advertencia del Guardián: CLEARED |
| SI | 3.113 | 2.685 | -9.85% | 316.2 min | 15 min | 0.0150644 (-4.3%) | 0.0613 | $448,519 | esperando positivo | advertencia del Guardián: CHALLENGED |

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
| Token | Abierta (Lima) | Cerrada (Lima) | Duración | P&L neto $ | Costos pagados $ | Motivo de salida | Modo | Guardián |
|---|---|---|---|---|---|---|---|---|
| mihao | 07:35:51 | 07:43:30 | 7.7 min | +0.0012 | 0.1312 | tiempo máximo 5 min (7.7 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CLEARED |
| TripleT | 07:35:51 | 07:39:04 | 3.2 min | -0.0659 | 0.1421 | stop pre-compra -1.5%: P&L neto -2.07% | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CLEARED |
| TWO | 07:29:12 | 07:35:51 | 6.6 min | -0.0636 | 0.1469 | tiempo máximo 5 min (6.6 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CLEARED |
| QEPE | 07:13:27 | 07:22:19 | 8.9 min | -0.2935 | 0.1468 | stop pre-compra: precio ejecutable 0.000631219 <= stop 0.000656846 | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| Cupsey | 07:04:40 | 07:09:54 | 5.2 min | +0.0961 | 0.1399 | objetivo neto alcanzado: P&L neto $+0.0893 >= objetivo neto $0.0050 | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| Punch | 06:56:33 | 06:58:28 | 1.9 min | -0.2153 | 0.1471 | stop pre-compra: precio ejecutable 0.000525972 <= stop 0.00053298 | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| RUMORS | 06:50:00 | 06:56:33 | 6.6 min | -0.0916 | 0.1453 | tiempo máximo 5 min (6.6 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CLEARED |
| LDR | 06:41:42 | 06:50:00 | 8.3 min | +0.0248 | 0.1470 | tiempo máximo 5 min (8.3 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| mihao | 06:41:42 | 06:50:00 | 8.3 min | -0.0345 | 0.1470 | tiempo máximo 5 min (8.3 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CLEARED |
| USELESS | 06:35:01 | 06:41:42 | 6.7 min | -0.0449 | 0.1470 | tiempo máximo 5 min (6.7 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| PINO | 06:35:01 | 06:38:04 | 3.0 min | -0.0528 | 0.1427 | stop pre-compra -1.5%: P&L neto -1.54% | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| QEPE (entrada forzada cada 5 min) | 06:12:33 | 06:20:10 | 7.6 min | +0.0669 | 0.1370 | tiempo máximo 5 min (7.6 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| Cupsey | 06:05:33 | 06:12:33 | 7.0 min | -0.0302 | 0.1376 | tiempo máximo 5 min (7.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| STONK | 05:58:33 | 06:05:33 | 7.0 min | -0.0086 | 0.1248 | tiempo máximo 5 min (7.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| FUNNY | 05:51:02 | 05:54:33 | 3.5 min | -0.0796 | 0.1464 | stop pre-compra -1.5%: P&L neto -2.15% | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| TWO | 05:51:02 | 05:54:33 | 3.5 min | -0.1487 | 0.1364 | stop pre-compra: precio ejecutable 0.00224998 <= stop 0.00232829 | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CLEARED |
| Fartcoin | 05:44:03 | 05:51:02 | 7.0 min | -0.0142 | 0.1463 | tiempo máximo 5 min (7.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CLEARED |
| Miharu (entrada forzada cada 5 min) | 05:29:11 | 05:33:08 | 3.9 min | -1.4822 | 0.1377 | stop pre-compra: precio ejecutable 6.2859e-06 <= stop 8.85111e-06 | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| Punch (entrada forzada cada 5 min) | 05:21:55 | 05:25:27 | 3.5 min | -0.5663 | 0.1465 | stop pre-compra: precio ejecutable 0.000517128 <= stop 0.000570585 | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| SI | 05:15:13 | 05:18:08 | 2.9 min | -0.1121 | 0.1227 | stop pre-compra: precio ejecutable 0.0156669 <= stop 0.0157994 | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| USELESS | 05:08:12 | 05:15:13 | 7.0 min | -0.0502 | 0.1466 | tiempo máximo 5 min (7.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| PINO | 05:01:00 | 05:04:16 | 3.3 min | -0.0941 | 0.1463 | stop pre-compra -1.7%: P&L neto -2.12% | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| QEPE | 04:54:09 | 05:01:00 | 6.9 min | -0.2176 | 0.1463 | stop pre-compra: precio ejecutable 0.000436184 <= stop 0.000440143 | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| mihao | 04:54:09 | 05:01:00 | 6.9 min | +0.1897 | 0.1458 | objetivo neto alcanzado: P&L neto $+0.1893 >= objetivo neto $0.0574 | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CLEARED |
| TWO | 04:47:08 | 04:54:09 | 7.0 min | +0.4031 | 0.1466 | objetivo neto alcanzado: P&L neto $+0.4034 >= objetivo neto $0.0517 | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CLEARED |
| STONK | 04:32:48 | 04:39:35 | 6.8 min | -0.0164 | 0.1278 | tiempo máximo 5 min (6.8 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| LIANG | 04:25:18 | 04:29:12 | 3.9 min | -0.2565 | 0.1388 | stop pre-compra: precio ejecutable 0.000110897 <= stop 0.000115121 | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| FUNNY | 04:18:29 | 04:25:18 | 6.8 min | -0.0766 | 0.1270 | tiempo máximo 5 min (6.8 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| LDR | 04:18:29 | 04:25:18 | 6.8 min | -0.1587 | 0.1465 | stop pre-compra -5.0%: P&L neto -5.42% | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CHALLENGED |
| Fartcoin | 04:11:25 | 04:18:29 | 7.1 min | -0.0289 | 0.1463 | tiempo máximo 5 min (7.1 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) | advertencia del Guardián: CLEARED |

## Criptomonedas operadas y capital invertido
- **Capital invertido ahora: $6.558** en 2 posición(es) · disponible en USDC: $2.675
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| mihao (`4CxjZy…`) | memecoin | 5 | 5 | 20.180 | 20.302 |
| TripleT (`J8PSdN…`) | memecoin | 4 | 4 | 15.840 | 15.728 |
| TWO (`7jHGjf…`) | memecoin | 5 | 5 | 15.320 | 15.882 |
| QEPE (`A5uLjx…`) | desconocida | 4 | 4 | 14.690 | 14.234 |
| Punch (`NV2RYH…`) | memecoin | 3 | 3 | 12.930 | 12.101 |
| STONK (`6GmAFS…`) | desconocida | 3 | 3 | 12.280 | 12.271 |
| PINO (`6d9fD5…`) | memecoin | 3 | 3 | 11.090 | 11.031 |
| RUMORS (`CV8u67…`) | memecoin | 3 | 2 | 9.490 | 5.986 |
| CATE (`Ai66LH…`) | memecoin | 2 | 2 | 9.340 | 9.287 |
| JOSE (`nHNRQx…`) | desconocida | 2 | 2 | 9.040 | 9.650 |
| Fartcoin (`9BB6NF…`) | memecoin | 2 | 2 | 7.900 | 7.906 |
| USELESS (`Dz9mQ9…`) | consolidado | 2 | 2 | 7.730 | 7.685 |
| SI (`DEW9dS…`) | desconocida | 2 | 1 | 7.230 | 4.129 |
| FUNNY (`GVzhPx…`) | memecoin | 2 | 2 | 6.450 | 6.324 |
| Cupsey (`8nLYWB…`) | memecoin | 2 | 2 | 6.300 | 6.400 |
| LDR (`63SErN…`) | memecoin | 2 | 2 | 6.230 | 6.146 |
| Miharu (`FPGBFN…`) | memecoin | 1 | 1 | 5.000 | 3.534 |
| VINE (`6AJcP7…`) | memecoin | 1 | 1 | 4.720 | 4.676 |
| GROKAMI (`AUpmNm…`) | ia | 1 | 1 | 4.530 | 4.171 |
| Clownflare (`8Tb6Gx…`) | memecoin | 1 | 1 | 3.350 | 3.181 |
| LIANG (`h649hR…`) | memecoin | 1 | 1 | 2.840 | 2.601 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 53, desconocida 23, consolidado 9, infraestructura 1, ia 1, gaming 1

## Candidatos de la ronda
ninguno

## Veredictos del Guardián
- qrBTC: **REJECTED** — 3 wallets del top10 con 2.154%-2.164% del supply (porcentaje casi idéntico: patrón de wallets controladas); RugCheck score 69 > 60
- QLAUDIA: **REJECTED** — 4 wallets del top10 con 0.947%-0.958% del supply (porcentaje casi idéntico: patrón de wallets controladas)
- mihao: **CLEARED** — sin riesgos críticos
- TOWN: **REJECTED** — 3 wallets del top10 con 2.020%-2.031% del supply (porcentaje casi idéntico: patrón de wallets controladas)
- USELESS: **CHALLENGED** — sin riesgos críticos (alertas: top10_moderado)

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
- QLAUDIA: **TESORERO RECHAZA** — STOP TOTAL activo: patrimonio $9.91 <= $10

## Rechazos de hoy por motivo
- liquidez: 4334
- mcap: 443
- volumen: 303
- sin_precio: 60
- actividad: 36
- veto:concentracion: 13
- scalping:sin_velas_1m: 11
- veto:clusters: 7
- veto:lp_libre: 4
- scalping:volumen: 3
- pausa: 3
- veto:mint: 2
- veto:clusters_mod: 1
- scalping:no_cubre_costos: 1
- veto:sin_ventas: 1
