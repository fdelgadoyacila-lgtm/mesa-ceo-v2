# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-09 18:25 (hora de Lima) · ronda 55 · última ronda procesada 55

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $15.793** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $9.165
- Reserva SOL: 0.03 SOL ≈ $1.861
- Posiciones (valor conservador): $4.767

## P&L y riesgo
- Hoy: realizado $+0.966 · operaciones 13/20 · fallidas 1
- Total realizado: **$+0.966** · no realizado: **$-0.159**
- Riesgo restante hoy: $2.00 antes del bloqueo · STOP TOTAL si patrimonio ≤ $10
- Drawdown máx: 3.3% · actual 2.9%
- Operaciones cerradas: 6 · ganadoras 3 · perdedoras 3 · órdenes fallidas/expiradas 2

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.00590 |
| Priority fee | 0.11976 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 0.39605 |
| Apertura de cuenta de token (renta) | 0.88668 |
| Renta recuperada al cerrar cuenta | 0.76026 |
| **Total entrada** | 1.23172 |
| **Total salida** | -0.58358 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (6 cerradas): $-9.305 · mantener SOL (sobre $15): $-0.015 (SOL $62.07 → $62.01)

## Posiciones abiertas
| Token | Costo $ | Valor venta Jupiter $ | P&L neto | Tiempo abierta | Máx | Stop pre-compra | Objetivo neto $ | Liquidez | Estado |
|---|---|---|---|---|---|---|---|---|---|
| CATE | 4.939 | 4.780 | -0.92% | 7.0 min | 5 min | 0.0199981 (-1.5%) | 0.0294 | $1,311,156 | ok |

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
| Token | Abierta (Lima) | Cerrada (Lima) | Duración | P&L neto $ | Costos pagados $ | Motivo de salida | Modo |
|---|---|---|---|---|---|---|---|
| TWO | 18:18:08 | 18:22:01 | 3.9 min | -0.2851 | 0.1521 | stop pre-compra -5.0%: P&L neto -5.69% | PAPEL (fill simulado con cotización real de Jupiter) |
| STONK | 17:45:10 | 17:54:03 | 8.9 min | -0.0078 | 0.1414 | tiempo máximo 5 min (8.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| JOSE | 17:45:10 | 17:54:03 | 8.9 min | +0.7444 | 0.1381 | objetivo neto alcanzado: P&L neto $+0.7475 >= objetivo neto $0.1088 | PAPEL (fill simulado con cotización real de Jupiter) |
| TripleT | 17:33:10 | 17:41:04 | 7.9 min | +0.0163 | 0.1528 | tiempo máximo 5 min (7.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| TWO | 17:21:03 | 17:29:04 | 8.0 min | +0.5406 | 0.1525 | objetivo neto alcanzado: P&L neto $+0.5409 >= objetivo neto $0.0327 | PAPEL (fill simulado con cotización real de Jupiter) |
| mihao | 16:58:25 | 17:06:25 | 8.0 min | -0.0421 | 0.1363 | tiempo máximo 5 min (8.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |

## Criptomonedas operadas y capital invertido
- **Capital invertido ahora: $4.939** en 1 posición(es) · disponible en USDC: $9.165
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| TWO (`7jHGjf…`) | memecoin | 2 | 2 | 8.780 | 9.087 |
| CATE (`Ai66LH…`) | memecoin | 1 | 0 | 4.800 | 0.000 |
| JOSE (`nHNRQx…`) | desconocida | 1 | 1 | 4.660 | 5.416 |
| TripleT (`J8PSdN…`) | memecoin | 1 | 1 | 4.650 | 4.692 |
| STONK (`6GmAFS…`) | desconocida | 1 | 1 | 4.580 | 4.587 |
| mihao (`4CxjZy…`) | memecoin | 1 | 1 | 4.500 | 4.468 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 43, desconocida 11, consolidado 2

## Candidatos de la ronda
mihao(solana), Fartcoin(solana)

## Veredictos del Guardián
- mihao: **CLEARED** — sin riesgos críticos
- Fartcoin: **CLEARED** — sin riesgos críticos
- Punch: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- CLAUDIA: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- Pois: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
Ninguna.

## Rechazos de hoy por motivo
- liquidez: 2415
- mcap: 217
- volumen: 157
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
- **VENTA EJECUTADA (papel)** — TWO `7jHGjfwer6d7eMjvPuHJdxpRxsQk7TDZ7BxVyHEFpump` · recibido neto $4.7240 · P&L neto $-0.2851 · motivo: stop pre-compra -5.0%: P&L neto -5.69%
- **STOP** — TWO: stop pre-compra -5.0%: P&L neto -5.69% · P&L neto $-0.285
