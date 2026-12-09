# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-09 17:52 (hora de Lima) · ronda 47 · última ronda procesada 47

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $15.147** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $4.153
- Reserva SOL: 0.03 SOL ≈ $1.867
- Posiciones (valor conservador): $9.126

## P&L y riesgo
- Hoy: realizado $+0.515 · operaciones 8/20 · fallidas 1
- Total realizado: **$+0.515** · no realizado: **$-0.368**
- Riesgo restante hoy: $2.00 antes del bloqueo · STOP TOTAL si patrimonio ≤ $10
- Drawdown máx: 3.1% · actual 2.4%
- Operaciones cerradas: 3 · ganadoras 2 · perdedoras 1 · órdenes fallidas/expiradas 2

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.00341 |
| Priority fee | 0.06356 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 0.24828 |
| Apertura de cuenta de token (renta) | 0.63388 |
| Renta recuperada al cerrar cuenta | 0.37997 |
| **Total entrada** | 0.87387 |
| **Total salida** | -0.30471 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (3 cerradas): $+0.082 · mantener SOL (sobre $15): $+0.067 (SOL $62.07 → $62.35)

## Posiciones abiertas
| Token | Costo $ | Valor venta Jupiter $ | P&L neto | Tiempo abierta | Máx | Stop pre-compra | Objetivo neto $ | Liquidez | Estado |
|---|---|---|---|---|---|---|---|---|---|
| JOSE | 4.791 | 4.551 | -2.45% | 7.5 min | 5 min | 2.69153e-05 (-5.0%) | 0.1088 | $11,527 | ok |
| STONK | 4.708 | 4.581 | -0.03% | 7.5 min | 5 min | 0.0633982 (-1.5%) | 0.0496 | $1,039,554 | ok |

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
| Token | Abierta (Lima) | Cerrada (Lima) | Duración | P&L neto $ | Costos pagados $ | Motivo de salida | Modo |
|---|---|---|---|---|---|---|---|
| TripleT | 17:33:10 | 17:41:04 | 7.9 min | +0.0163 | 0.1528 | tiempo máximo 5 min (7.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| TWO | 17:21:03 | 17:29:04 | 8.0 min | +0.5406 | 0.1525 | objetivo neto alcanzado: P&L neto $+0.5409 >= objetivo neto $0.0327 | PAPEL (fill simulado con cotización real de Jupiter) |
| mihao | 16:58:25 | 17:06:25 | 8.0 min | -0.0421 | 0.1363 | tiempo máximo 5 min (8.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |

## Criptomonedas operadas y capital invertido
- **Capital invertido ahora: $9.499** en 2 posición(es) · disponible en USDC: $4.153
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| JOSE (`nHNRQx…`) | desconocida | 1 | 0 | 4.660 | 0.000 |
| TripleT (`J8PSdN…`) | memecoin | 1 | 1 | 4.650 | 4.692 |
| STONK (`6GmAFS…`) | desconocida | 1 | 0 | 4.580 | 0.000 |
| mihao (`4CxjZy…`) | memecoin | 1 | 1 | 4.500 | 4.468 |
| TWO (`7jHGjf…`) | memecoin | 1 | 1 | 3.910 | 4.476 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 53, desconocida 19, consolidado 2

## Candidatos de la ronda
ALT(solana), Fartcoin(solana)

## Veredictos del Guardián
Sin revisiones esta ronda.

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
Ninguna.

## Rechazos de hoy por motivo
- liquidez: 2108
- mcap: 196
- volumen: 129
- scalping:sin_velas_1m: 82
- scalping:volumen: 38
- actividad: 21
- scalping:momentum: 9
- sin_velas: 6
- veto:clusters: 6
- veto:concentracion: 5
- scalping:no_cubre_costos: 4
- clase_C:debil: 3
- no_trade: 3
- ventaja: 2
- veto:mint: 2
