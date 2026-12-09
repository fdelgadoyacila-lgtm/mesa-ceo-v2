# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-09 18:36 (hora de Lima) · ronda 58 · última ronda procesada 58

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $15.729** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $10.564
- Reserva SOL: 0.03 SOL ≈ $1.862
- Posiciones (valor conservador): $3.302

## P&L y riesgo
- Hoy: realizado $+0.916 · operaciones 15/20 · fallidas 1
- Total realizado: **$+0.916** · no realizado: **$-0.187**
- Riesgo restante hoy: $2.00 antes del bloqueo · STOP TOTAL si patrimonio ≤ $10
- Drawdown máx: 3.3% · actual 2.1%
- Operaciones cerradas: 7 · ganadoras 3 · perdedoras 4 · órdenes fallidas/expiradas 2

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.00683 |
| Priority fee | 0.14462 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 0.43973 |
| Apertura de cuenta de token (renta) | 1.01359 |
| Renta recuperada al cerrar cuenta | 0.88668 |
| **Total entrada** | 1.41507 |
| **Total salida** | -0.69697 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (7 cerradas): $-9.445 · mantener SOL (sobre $15): $+0.000

## Posiciones abiertas
| Token | Costo $ | Valor venta Jupiter $ | P&L neto | Tiempo abierta | Máx | Stop pre-compra | Objetivo neto $ | Liquidez | Estado |
|---|---|---|---|---|---|---|---|---|---|
| Clownflare | 3.490 | 0.000 | +0.00% | 2.3 min | 5 min | 2.91721e-05 (-5.0%) | 0.0136 | $13,693 | ok |

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
| Token | Abierta (Lima) | Cerrada (Lima) | Duración | P&L neto $ | Costos pagados $ | Motivo de salida | Modo |
|---|---|---|---|---|---|---|---|
| CATE | 18:18:08 | 18:26:03 | 7.9 min | -0.0502 | 0.1522 | tiempo máximo 5 min (7.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| TWO | 18:18:08 | 18:22:01 | 3.9 min | -0.2851 | 0.1521 | stop pre-compra -5.0%: P&L neto -5.69% | PAPEL (fill simulado con cotización real de Jupiter) |
| STONK | 17:45:10 | 17:54:03 | 8.9 min | -0.0078 | 0.1414 | tiempo máximo 5 min (8.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| JOSE | 17:45:10 | 17:54:03 | 8.9 min | +0.7444 | 0.1381 | objetivo neto alcanzado: P&L neto $+0.7475 >= objetivo neto $0.1088 | PAPEL (fill simulado con cotización real de Jupiter) |
| TripleT | 17:33:10 | 17:41:04 | 7.9 min | +0.0163 | 0.1528 | tiempo máximo 5 min (7.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| TWO | 17:21:03 | 17:29:04 | 8.0 min | +0.5406 | 0.1525 | objetivo neto alcanzado: P&L neto $+0.5409 >= objetivo neto $0.0327 | PAPEL (fill simulado con cotización real de Jupiter) |
| mihao | 16:58:25 | 17:06:25 | 8.0 min | -0.0421 | 0.1363 | tiempo máximo 5 min (8.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |

## Criptomonedas operadas y capital invertido
- **Capital invertido ahora: $3.490** en 1 posición(es) · disponible en USDC: $10.564
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| TWO (`7jHGjf…`) | memecoin | 2 | 2 | 8.780 | 9.087 |
| CATE (`Ai66LH…`) | memecoin | 1 | 1 | 4.800 | 4.776 |
| JOSE (`nHNRQx…`) | desconocida | 1 | 1 | 4.660 | 5.416 |
| TripleT (`J8PSdN…`) | memecoin | 1 | 1 | 4.650 | 4.692 |
| STONK (`6GmAFS…`) | desconocida | 1 | 1 | 4.580 | 4.587 |
| mihao (`4CxjZy…`) | memecoin | 1 | 1 | 4.500 | 4.468 |
| Clownflare (`8Tb6Gx…`) | memecoin | 1 | 0 | 3.350 | 0.000 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 45, desconocida 17, consolidado 2, ia 2

## Candidatos de la ronda
Clownflare(solana), CLAUDIA(solana)

## Veredictos del Guardián
- Clownflare: **CLEARED** — sin riesgos críticos

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
- Clownflare: **COMPRA $3.35 (papel)** — puntaje 83.0

## Rechazos de hoy por motivo
- liquidez: 2519
- mcap: 222
- volumen: 169
- scalping:sin_velas_1m: 88
- scalping:volumen: 39
- actividad: 21
- scalping:momentum: 11
- veto:clusters: 8
- sin_velas: 6
- veto:concentracion: 5
- scalping:no_cubre_costos: 5
- no_trade: 4
- clase_C:debil: 3
- ventaja: 2
- veto:mint: 2

## Alertas de la ronda
- **COMPRA EJECUTADA (papel)** — Clownflare `8Tb6GxQByqYfq9R4rh2F5hYPVkNtrsDERMmWXBtFpump` · $3.35 USDC · 107668.888211 tokens · costos $0.1397 · puntaje 83.0 · Guardián CLEARED · categoría memecoin
