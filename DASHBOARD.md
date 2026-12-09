# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-09 17:00 (hora de Lima) · ronda 34 · última ronda procesada 34

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $14.760** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $8.506
- Reserva SOL: 0.03 SOL ≈ $1.859
- Posiciones (valor conservador): $4.395

## P&L y riesgo
- Hoy: realizado $+0.000 · operaciones 1/20 · fallidas 1
- Total realizado: **$+0.000** · no realizado: **$-0.237**
- Riesgo restante hoy: $2.00 antes del bloqueo · STOP TOTAL si patrimonio ≤ $10
- Drawdown máx: 1.6% · actual 0.0%
- Operaciones cerradas: 0 · ganadoras 0 · perdedoras 0 · órdenes fallidas/expiradas 2

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.00031 |
| Priority fee | 0.00496 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 0.01305 |
| Apertura de cuenta de token (renta) | 0.12622 |
| Renta recuperada al cerrar cuenta | 0.00000 |
| **Total entrada** | 0.14454 |
| **Total salida** | 0.00000 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (0 cerradas): $+0.000 · mantener SOL (sobre $15): $-0.044 (SOL $62.07 → $61.89)

## Posiciones abiertas
| Token | Costo $ | Valor venta Jupiter $ | P&L neto | Tiempo abierta | Máx | Stop pre-compra | Objetivo neto $ | Liquidez | Estado |
|---|---|---|---|---|---|---|---|---|---|
| mihao | 4.631 | 0.000 | +0.00% | 2.5 min | 5 min | 0.00275219 (-1.5%) | 0.0751 | $205,625 | ok |

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
Ninguna todavía.

## Criptomonedas operadas y capital invertido
- **Capital invertido ahora: $4.631** en 1 posición(es) · disponible en USDC: $8.506
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| mihao (`4CxjZy…`) | memecoin | 1 | 0 | 4.500 | 0.000 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 55, desconocida 20, consolidado 6, ia 2

## Candidatos de la ronda
USELESS(solana), JOB(solana)

## Veredictos del Guardián
- USELESS: **CHALLENGED** — sin riesgos críticos (alertas: top10_moderado)
- JOB: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- mihao: **CLEARED** — sin riesgos críticos
- RUMORS: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- SI: **CLEARED** — sin riesgos críticos

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
- RUMORS: **FALLIDA** — swap no construido: HTTP 429: {"code":429,"message":"[API Gateway] Too many requests"}
- mihao: **COMPRA $4.50 (papel)** — puntaje 82.5

## Rechazos de hoy por motivo
- liquidez: 1512
- mcap: 145
- volumen: 74
- scalping:sin_velas_1m: 62
- scalping:volumen: 38
- actividad: 18
- scalping:momentum: 9
- sin_velas: 6
- veto:clusters: 6
- veto:concentracion: 4
- clase_C:debil: 3
- ventaja: 2
- no_trade: 2
- veto:mint: 2
- scalping:no_cubre_costos: 2

## Alertas de la ronda
- **ERROR DE EJECUCIÓN** — compra RUMORS: ['swap no construido: HTTP 429: {"code":429,"message":"[API Gateway] Too many requests"}']
- **COMPRA EJECUTADA (papel)** — mihao `4CxjZyMNoF1p6eXHXHv1TWpS2X47CuUmLwtGe18spump` · $4.50 USDC · 1605.735499 tokens · costos $0.1315 · puntaje 82.5 · Guardián CLEARED · categoría memecoin
