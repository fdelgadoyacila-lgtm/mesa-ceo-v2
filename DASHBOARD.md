# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-10 03:52 (hora de Lima) · ronda 184 · última ronda procesada 184

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $14.956** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $8.716
- Reserva SOL: 0.03 SOL ≈ $1.792
- Posiciones (valor conservador): $4.447

## P&L y riesgo
- Hoy: realizado $-0.321 · operaciones 7 (sin límite diario) · fallidas 0
- Total realizado: **$+0.263** · no realizado: **$-0.237**
- Bloqueo de pérdida diaria: DESACTIVADO en papel (Fabian 2026-12-10) · STOP TOTAL si patrimonio ≤ $10
- Entradas forzadas (papel): si pasan 5 min sin abrir posición y hay cupo, se abre la mejor candidata con cotización real de compra y venta · última entrada: 03:50:53 (Lima)
- Bucle del job: 2026-12-10 03:52:55 · 1 revisiones · 1 búsquedas de entradas · error: ninguno
- Último intento forzado: ninguno todavía
- Drawdown máx: 6.8% · actual 6.8%
- Operaciones cerradas: 13 · ganadoras 3 · perdedoras 10 · órdenes fallidas/expiradas 1

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.01232 |
| Priority fee | 0.25917 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 0.62931 |
| Apertura de cuenta de token (renta) | 1.75651 |
| Renta recuperada al cerrar cuenta | 1.63490 |
| **Total entrada** | 2.34422 |
| **Total salida** | -1.32181 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (13 cerradas): $-12.871 · mantener SOL (sobre $15): $-0.591 (SOL $62.07 → $59.63)

## Posiciones abiertas
| Token | Costo $ | Valor venta Jupiter $ | P&L neto | Tiempo abierta | Máx | Stop pre-compra | Objetivo neto $ | Liquidez | Estado |
|---|---|---|---|---|---|---|---|---|---|
| mihao | 4.685 | 0.000 | +0.00% | 2.0 min | 5 min | 0.00255197 (-1.5%) | 0.0085 | $194,138 | ok |

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
| Token | Abierta (Lima) | Cerrada (Lima) | Duración | P&L neto $ | Costos pagados $ | Motivo de salida | Modo |
|---|---|---|---|---|---|---|---|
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
- **Capital invertido ahora: $4.685** en 1 posición(es) · disponible en USDC: $8.716
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| TripleT (`J8PSdN…`) | memecoin | 3 | 3 | 12.560 | 12.494 |
| mihao (`4CxjZy…`) | memecoin | 2 | 1 | 9.060 | 4.468 |
| TWO (`7jHGjf…`) | memecoin | 2 | 2 | 8.780 | 9.087 |
| CATE (`Ai66LH…`) | memecoin | 1 | 1 | 4.800 | 4.776 |
| VINE (`6AJcP7…`) | memecoin | 1 | 1 | 4.720 | 4.676 |
| JOSE (`nHNRQx…`) | desconocida | 1 | 1 | 4.660 | 5.416 |
| STONK (`6GmAFS…`) | desconocida | 1 | 1 | 4.580 | 4.587 |
| Clownflare (`8Tb6Gx…`) | memecoin | 1 | 1 | 3.350 | 3.181 |
| RUMORS (`CV8u67…`) | memecoin | 1 | 1 | 3.330 | 3.204 |
| QEPE (`A5uLjx…`) | desconocida | 1 | 1 | 2.780 | 2.704 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 116, desconocida 23, consolidado 7, ia 1

## Candidatos de la ronda
ninguno

## Veredictos del Guardián
- AU79: **REJECTED** — solo 92 holders (< 100)
- AU79: **CHALLENGED** — sin riesgos críticos (alertas: lp_libre, rugcheck_score_mod, rc_riesgo)
- DEBTDOG: **CLEARED** — sin riesgos críticos
- SHRINCS: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- CBUCKS: **CHALLENGED** — sin riesgos críticos (alertas: concentracion_mod, clusters_mod)
- CATE: **CLEARED** — sin riesgos críticos

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
- mihao: **COMPRA $4.56 (papel)** — puntaje 76.3

## Rechazos de hoy por motivo
- liquidez: 2049
- mcap: 204
- volumen: 166
- sin_precio: 33
- veto:concentracion: 10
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
- **VENTA EJECUTADA (papel)** — QEPE `A5uLjxNRJEJeR7gUGYGJJePXkFC6Wijq7neJnh3s5AaL` · recibido neto $2.8138 · P&L neto $-0.0892 · motivo: tiempo máximo 5 min (6.8 min desde la entrada): cierre
- **COMPRA EJECUTADA (papel)** — mihao `4CxjZyMNoF1p6eXHXHv1TWpS2X47CuUmLwtGe18spump` · $4.56 USDC · 1753.628637 tokens · costos $0.1246 · puntaje 76.3 · Guardián CLEARED · categoría memecoin
