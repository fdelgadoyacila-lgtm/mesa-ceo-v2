# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-09 18:21 (hora de Lima) · ronda 54 · última ronda procesada 54

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $15.725** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $4.441
- Reserva SOL: 0.03 SOL ≈ $1.859
- Posiciones (valor conservador): $9.425

## P&L y riesgo
- Hoy: realizado $+1.251 · operaciones 12/20 · fallidas 1
- Total realizado: **$+1.251** · no realizado: **$-0.523**
- Riesgo restante hoy: $2.00 antes del bloqueo · STOP TOTAL si patrimonio ≤ $10
- Drawdown máx: 3.3% · actual 0.1%
- Operaciones cerradas: 5 · ganadoras 3 · perdedoras 2 · órdenes fallidas/expiradas 2

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.00528 |
| Priority fee | 0.10735 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 0.39605 |
| Apertura de cuenta de token (renta) | 0.88668 |
| Renta recuperada al cerrar cuenta | 0.63388 |
| **Total entrada** | 1.23172 |
| **Total salida** | -0.47023 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (5 cerradas): $-4.435 · mantener SOL (sobre $15): $-0.020 (SOL $62.07 → $61.99)

## Posiciones abiertas
| Token | Costo $ | Valor venta Jupiter $ | P&L neto | Tiempo abierta | Máx | Stop pre-compra | Objetivo neto $ | Liquidez | Estado |
|---|---|---|---|---|---|---|---|---|---|
| TWO | 5.009 | 0.000 | +0.00% | 3.0 min | 5 min | 0.00072447 (-5.0%) | 0.0977 | $68,554 | ok |
| CATE | 4.939 | 0.000 | +0.00% | 3.0 min | 5 min | 0.0199981 (-1.5%) | 0.0294 | $1,316,516 | ok |

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
| Token | Abierta (Lima) | Cerrada (Lima) | Duración | P&L neto $ | Costos pagados $ | Motivo de salida | Modo |
|---|---|---|---|---|---|---|---|
| STONK | 17:45:10 | 17:54:03 | 8.9 min | -0.0078 | 0.1414 | tiempo máximo 5 min (8.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| JOSE | 17:45:10 | 17:54:03 | 8.9 min | +0.7444 | 0.1381 | objetivo neto alcanzado: P&L neto $+0.7475 >= objetivo neto $0.1088 | PAPEL (fill simulado con cotización real de Jupiter) |
| TripleT | 17:33:10 | 17:41:04 | 7.9 min | +0.0163 | 0.1528 | tiempo máximo 5 min (7.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| TWO | 17:21:03 | 17:29:04 | 8.0 min | +0.5406 | 0.1525 | objetivo neto alcanzado: P&L neto $+0.5409 >= objetivo neto $0.0327 | PAPEL (fill simulado con cotización real de Jupiter) |
| mihao | 16:58:25 | 17:06:25 | 8.0 min | -0.0421 | 0.1363 | tiempo máximo 5 min (8.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |

## Criptomonedas operadas y capital invertido
- **Capital invertido ahora: $9.948** en 2 posición(es) · disponible en USDC: $4.441
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| TWO (`7jHGjf…`) | memecoin | 2 | 1 | 8.780 | 4.476 |
| CATE (`Ai66LH…`) | memecoin | 1 | 0 | 4.800 | 0.000 |
| JOSE (`nHNRQx…`) | desconocida | 1 | 1 | 4.660 | 5.416 |
| TripleT (`J8PSdN…`) | memecoin | 1 | 1 | 4.650 | 4.692 |
| STONK (`6GmAFS…`) | desconocida | 1 | 1 | 4.580 | 4.587 |
| mihao (`4CxjZy…`) | memecoin | 1 | 1 | 4.500 | 4.468 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 57, desconocida 15, defi 5, consolidado 2

## Candidatos de la ronda
STRN(solana), TWO(solana)

## Veredictos del Guardián
- STRN: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod, lp_libre, rugcheck_score_mod, rc_riesgo)
- TWO: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- CATE: **CLEARED** — sin riesgos críticos
- CLAUDIA: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- Lucy: **REJECTED** — RugCheck score 76 > 60
- JOB: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
- TWO: **COMPRA $4.87 (papel)** — puntaje 84.5
- STRN: **NO TRADE** — API caída: Jupiter no dio precio
- CATE: **COMPRA $4.80 (papel)** — puntaje 70.3

## Rechazos de hoy por motivo
- liquidez: 2383
- mcap: 214
- volumen: 155
- scalping:sin_velas_1m: 88
- scalping:volumen: 39
- actividad: 21
- scalping:momentum: 9
- veto:clusters: 8
- sin_velas: 6
- veto:concentracion: 5
- scalping:no_cubre_costos: 5
- no_trade: 4
- clase_C:debil: 3
- ventaja: 2
- veto:mint: 2

## Alertas de la ronda
- **COMPRA EJECUTADA (papel)** — TWO `7jHGjfwer6d7eMjvPuHJdxpRxsQk7TDZ7BxVyHEFpump` · $4.87 USDC · 6281.350059 tokens · costos $0.1391 · puntaje 84.5 · Guardián CHALLENGED · categoría memecoin
- **COMPRA EJECUTADA (papel)** — CATE `Ai66LHZG9MCzg1WKdawwqduVAXpNDUuV8M3uyq5ppump` · $4.80 USDC · 236.539891 tokens · costos $0.1391 · puntaje 70.3 · Guardián CLEARED · categoría memecoin
