# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-09 17:36 (hora de Lima) · ronda 43 · última ronda procesada 43

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $15.252** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $8.846
- Reserva SOL: 0.03 SOL ≈ $1.868
- Posiciones (valor conservador): $4.538

## P&L y riesgo
- Hoy: realizado $+0.498 · operaciones 5/20 · fallidas 1
- Total realizado: **$+0.498** · no realizado: **$-0.252**
- Riesgo restante hoy: $2.00 antes del bloqueo · STOP TOTAL si patrimonio ≤ $10
- Drawdown máx: 1.7% · actual 0.0%
- Operaciones cerradas: 2 · ganadoras 1 · perdedoras 1 · órdenes fallidas/expiradas 2

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.00217 |
| Priority fee | 0.04644 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 0.10540 |
| Apertura de cuenta de token (renta) | 0.37997 |
| Renta recuperada al cerrar cuenta | 0.25297 |
| **Total entrada** | 0.51454 |
| **Total salida** | -0.23353 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (2 cerradas): $-0.047 · mantener SOL (sobre $15): $+0.000

## Posiciones abiertas
| Token | Costo $ | Valor venta Jupiter $ | P&L neto | Tiempo abierta | Máx | Stop pre-compra | Objetivo neto $ | Liquidez | Estado |
|---|---|---|---|---|---|---|---|---|---|
| TripleT | 4.790 | 0.000 | +0.00% | 3.1 min | 5 min | 0.00248125 (-5.0%) | 0.0799 | $301,405 | ok |

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
| Token | Abierta (Lima) | Cerrada (Lima) | Duración | P&L neto $ | Costos pagados $ | Motivo de salida | Modo |
|---|---|---|---|---|---|---|---|
| TWO | 17:21:03 | 17:29:04 | 8.0 min | +0.5406 | 0.1525 | objetivo neto alcanzado: P&L neto $+0.5409 >= objetivo neto $0.0327 | PAPEL (fill simulado con cotización real de Jupiter) |
| mihao | 16:58:25 | 17:06:25 | 8.0 min | -0.0421 | 0.1363 | tiempo máximo 5 min (8.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |

## Criptomonedas operadas y capital invertido
- **Capital invertido ahora: $4.790** en 1 posición(es) · disponible en USDC: $8.846
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| TripleT (`J8PSdN…`) | memecoin | 1 | 0 | 4.650 | 0.000 |
| mihao (`4CxjZy…`) | memecoin | 1 | 1 | 4.500 | 4.468 |
| TWO (`7jHGjf…`) | memecoin | 1 | 1 | 3.910 | 4.476 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 57, desconocida 26, ia 3, consolidado 2, defi 1

## Candidatos de la ronda
CBUCKS(solana), TripleT(solana)

## Veredictos del Guardián
- CBUCKS: **CHALLENGED** — sin riesgos críticos (alertas: concentracion_mod, clusters_mod)
- TripleT: **CLEARED** — sin riesgos críticos
- JOB: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- STRN: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod, lp_libre, rugcheck_score_mod, rc_riesgo)
- CATE: **CLEARED** — sin riesgos críticos

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
- TripleT: **COMPRA $4.65 (papel)** — puntaje 71.4

## Rechazos de hoy por motivo
- liquidez: 1969
- mcap: 182
- volumen: 112
- scalping:sin_velas_1m: 78
- scalping:volumen: 38
- actividad: 21
- scalping:momentum: 9
- sin_velas: 6
- veto:clusters: 6
- veto:concentracion: 5
- clase_C:debil: 3
- no_trade: 3
- scalping:no_cubre_costos: 3
- ventaja: 2
- veto:mint: 2

## Alertas de la ronda
- **COMPRA EJECUTADA (papel)** — TripleT `J8PSdNP3QewKq2Z1JJJFDMaqF7KcaiJhR7gbr5KZpump` · $4.65 USDC · 1756.008010 tokens · costos $0.1398 · puntaje 71.4 · Guardián CLEARED · categoría memecoin
