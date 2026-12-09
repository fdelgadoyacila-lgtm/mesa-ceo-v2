# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-09 17:23 (hora de Lima) · ronda 40 · última ronda procesada 40

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $14.743** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $9.046
- Reserva SOL: 0.03 SOL ≈ $1.863
- Posiciones (valor conservador): $3.834

## P&L y riesgo
- Hoy: realizado $-0.042 · operaciones 3/20 · fallidas 1
- Total realizado: **$-0.042** · no realizado: **$-0.215**
- Riesgo restante hoy: $1.96 antes del bloqueo · STOP TOTAL si patrimonio ≤ $10
- Drawdown máx: 1.7% · actual 0.3%
- Operaciones cerradas: 1 · ganadoras 0 · perdedoras 1 · órdenes fallidas/expiradas 2

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.00124 |
| Priority fee | 0.02158 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 0.04213 |
| Apertura de cuenta de token (renta) | 0.25297 |
| Renta recuperada al cerrar cuenta | 0.12622 |
| **Total entrada** | 0.31150 |
| **Total salida** | -0.11980 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (1 cerradas): $-0.016 · mantener SOL (sobre $15): $+0.000

## Posiciones abiertas
| Token | Costo $ | Valor venta Jupiter $ | P&L neto | Tiempo abierta | Máx | Stop pre-compra | Objetivo neto $ | Liquidez | Estado |
|---|---|---|---|---|---|---|---|---|---|
| TWO | 4.049 | 0.000 | +0.00% | 2.8 min | 5 min | 0.000632551 (-5.0%) | 0.0327 | $64,329 | ok |

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
| Token | Abierta (Lima) | Cerrada (Lima) | Duración | P&L neto $ | Costos pagados $ | Motivo de salida | Modo |
|---|---|---|---|---|---|---|---|
| mihao | 16:58:25 | 17:06:25 | 8.0 min | -0.0421 | 0.1363 | tiempo máximo 5 min (8.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |

## Criptomonedas operadas y capital invertido
- **Capital invertido ahora: $4.049** en 1 posición(es) · disponible en USDC: $9.046
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| mihao (`4CxjZy…`) | memecoin | 1 | 1 | 4.500 | 4.468 |
| TWO (`7jHGjf…`) | memecoin | 1 | 0 | 3.910 | 0.000 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 62, desconocida 20, consolidado 2, ia 2

## Candidatos de la ronda
TWO(solana), STRN(solana)

## Veredictos del Guardián
- TWO: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- STRN: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod, lp_libre, rugcheck_score_mod, rc_riesgo)
- SI: **CLEARED** — sin riesgos críticos
- Punch: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- JOB: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
- TWO: **COMPRA $3.91 (papel)** — puntaje 84.2

## Rechazos de hoy por motivo
- liquidez: 1814
- mcap: 170
- volumen: 99
- scalping:sin_velas_1m: 75
- scalping:volumen: 38
- actividad: 20
- scalping:momentum: 9
- sin_velas: 6
- veto:clusters: 6
- veto:concentracion: 5
- clase_C:debil: 3
- no_trade: 3
- ventaja: 2
- veto:mint: 2
- scalping:no_cubre_costos: 2

## Alertas de la ronda
- **COMPRA EJECUTADA (papel)** — TWO `7jHGjfwer6d7eMjvPuHJdxpRxsQk7TDZ7BxVyHEFpump` · $3.91 USDC · 5758.813173 tokens · costos $0.1395 · puntaje 84.2 · Guardián CHALLENGED · categoría memecoin
