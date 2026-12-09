# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-09 18:06 (hora de Lima) · ronda 50 · última ronda procesada 50

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $16.255** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $14.389
- Reserva SOL: 0.03 SOL ≈ $1.866
- Posiciones (valor conservador): $0.000

## P&L y riesgo
- Hoy: realizado $+1.251 · operaciones 10/20 · fallidas 1
- Total realizado: **$+1.251** · no realizado: **$+0.000**
- Riesgo restante hoy: $2.00 antes del bloqueo · STOP TOTAL si patrimonio ≤ $10
- Drawdown máx: 3.1% · actual 0.0%
- Operaciones cerradas: 5 · ganadoras 3 · perdedoras 2 · órdenes fallidas/expiradas 2

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.00466 |
| Priority fee | 0.08256 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 0.31642 |
| Apertura de cuenta de token (renta) | 0.63388 |
| Renta recuperada al cerrar cuenta | 0.63388 |
| **Total entrada** | 0.87387 |
| **Total salida** | -0.47023 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (5 cerradas): $-4.435 · mantener SOL (sobre $15): $-0.007 (SOL $62.07 → $62.05)

## Posiciones abiertas
Ninguna.

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
| Token | Abierta (Lima) | Cerrada (Lima) | Duración | P&L neto $ | Costos pagados $ | Motivo de salida | Modo |
|---|---|---|---|---|---|---|---|
| STONK | 17:45:10 | 17:54:03 | 8.9 min | -0.0078 | 0.1414 | tiempo máximo 5 min (8.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| JOSE | 17:45:10 | 17:54:03 | 8.9 min | +0.7444 | 0.1381 | objetivo neto alcanzado: P&L neto $+0.7475 >= objetivo neto $0.1088 | PAPEL (fill simulado con cotización real de Jupiter) |
| TripleT | 17:33:10 | 17:41:04 | 7.9 min | +0.0163 | 0.1528 | tiempo máximo 5 min (7.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| TWO | 17:21:03 | 17:29:04 | 8.0 min | +0.5406 | 0.1525 | objetivo neto alcanzado: P&L neto $+0.5409 >= objetivo neto $0.0327 | PAPEL (fill simulado con cotización real de Jupiter) |
| mihao | 16:58:25 | 17:06:25 | 8.0 min | -0.0421 | 0.1363 | tiempo máximo 5 min (8.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |

## Criptomonedas operadas y capital invertido
- **Capital invertido ahora: $0.000** en 0 posición(es) · disponible en USDC: $14.389
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| JOSE (`nHNRQx…`) | desconocida | 1 | 1 | 4.660 | 5.416 |
| TripleT (`J8PSdN…`) | memecoin | 1 | 1 | 4.650 | 4.692 |
| STONK (`6GmAFS…`) | desconocida | 1 | 1 | 4.580 | 4.587 |
| mihao (`4CxjZy…`) | memecoin | 1 | 1 | 4.500 | 4.468 |
| TWO (`7jHGjf…`) | memecoin | 1 | 1 | 3.910 | 4.476 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 58, desconocida 19, ia 5, consolidado 2, defi 1

## Candidatos de la ronda
VCITY(solana), Cupsey(solana)

## Veredictos del Guardián
- VCITY: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- Cupsey: **REJECTED** — 4 wallets del top10 con 2.249%-2.260% del supply (porcentaje casi idéntico: patrón de wallets controladas)
- AU79: **CHALLENGED** — sin riesgos críticos (alertas: rugcheck_score_mod)
- Patchup: **REJECTED** — 6 wallets del top10 con 0.957%-0.969% del supply (porcentaje casi idéntico: patrón de wallets controladas)
- Buttcoin: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- CATE: **CLEARED** — sin riesgos críticos
- LDR: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
Ninguna.

## Rechazos de hoy por motivo
- liquidez: 2241
- mcap: 201
- volumen: 141
- scalping:sin_velas_1m: 86
- scalping:volumen: 38
- actividad: 21
- scalping:momentum: 9
- veto:clusters: 8
- sin_velas: 6
- veto:concentracion: 5
- scalping:no_cubre_costos: 5
- clase_C:debil: 3
- no_trade: 3
- ventaja: 2
- veto:mint: 2
