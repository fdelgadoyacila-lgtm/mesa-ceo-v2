# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-09 18:44 (hora de Lima) · ronda 60 · última ronda procesada 60

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $15.731** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $13.859
- Reserva SOL: 0.03 SOL ≈ $1.872
- Posiciones (valor conservador): $0.000

## P&L y riesgo
- Hoy: realizado $+0.721 · operaciones 16/20 · fallidas 1
- Total realizado: **$+0.721** · no realizado: **$+0.000**
- Riesgo restante hoy: $2.00 antes del bloqueo · STOP TOTAL si patrimonio ≤ $10
- Drawdown máx: 3.3% · actual 3.3%
- Operaciones cerradas: 8 · ganadoras 3 · perdedoras 5 · órdenes fallidas/expiradas 2

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.00746 |
| Priority fee | 0.15707 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 0.44204 |
| Apertura de cuenta de token (renta) | 1.01359 |
| Renta recuperada al cerrar cuenta | 1.01359 |
| **Total entrada** | 1.41507 |
| **Total salida** | -0.80851 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (8 cerradas): $-9.543 · mantener SOL (sobre $15): $+0.086 (SOL $62.07 → $62.43)

## Posiciones abiertas
Ninguna.

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
| Token | Abierta (Lima) | Cerrada (Lima) | Duración | P&L neto $ | Costos pagados $ | Motivo de salida | Modo |
|---|---|---|---|---|---|---|---|
| Clownflare | 18:34:03 | 18:37:24 | 3.3 min | -0.1948 | 0.1527 | stop pre-compra -5.0%: P&L neto -5.58% | PAPEL (fill simulado con cotización real de Jupiter) |
| CATE | 18:18:08 | 18:26:03 | 7.9 min | -0.0502 | 0.1522 | tiempo máximo 5 min (7.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| TWO | 18:18:08 | 18:22:01 | 3.9 min | -0.2851 | 0.1521 | stop pre-compra -5.0%: P&L neto -5.69% | PAPEL (fill simulado con cotización real de Jupiter) |
| STONK | 17:45:10 | 17:54:03 | 8.9 min | -0.0078 | 0.1414 | tiempo máximo 5 min (8.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| JOSE | 17:45:10 | 17:54:03 | 8.9 min | +0.7444 | 0.1381 | objetivo neto alcanzado: P&L neto $+0.7475 >= objetivo neto $0.1088 | PAPEL (fill simulado con cotización real de Jupiter) |
| TripleT | 17:33:10 | 17:41:04 | 7.9 min | +0.0163 | 0.1528 | tiempo máximo 5 min (7.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| TWO | 17:21:03 | 17:29:04 | 8.0 min | +0.5406 | 0.1525 | objetivo neto alcanzado: P&L neto $+0.5409 >= objetivo neto $0.0327 | PAPEL (fill simulado con cotización real de Jupiter) |
| mihao | 16:58:25 | 17:06:25 | 8.0 min | -0.0421 | 0.1363 | tiempo máximo 5 min (8.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |

## Criptomonedas operadas y capital invertido
- **Capital invertido ahora: $0.000** en 0 posición(es) · disponible en USDC: $13.859
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| TWO (`7jHGjf…`) | memecoin | 2 | 2 | 8.780 | 9.087 |
| CATE (`Ai66LH…`) | memecoin | 1 | 1 | 4.800 | 4.776 |
| JOSE (`nHNRQx…`) | desconocida | 1 | 1 | 4.660 | 5.416 |
| TripleT (`J8PSdN…`) | memecoin | 1 | 1 | 4.650 | 4.692 |
| STONK (`6GmAFS…`) | desconocida | 1 | 1 | 4.580 | 4.587 |
| mihao (`4CxjZy…`) | memecoin | 1 | 1 | 4.500 | 4.468 |
| Clownflare (`8Tb6Gx…`) | memecoin | 1 | 1 | 3.350 | 3.181 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 56, desconocida 14, defi 5, consolidado 2

## Candidatos de la ronda
STRN(solana), USELESS(solana)

## Veredictos del Guardián
- STRN: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod, lp_libre, rugcheck_score_mod, rc_riesgo)
- USELESS: **CHALLENGED** — sin riesgos críticos (alertas: top10_moderado)
- LDR: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- FUNNY: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- RUMORS: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
Ninguna.

## Rechazos de hoy por motivo
- liquidez: 2625
- mcap: 229
- volumen: 172
- scalping:sin_velas_1m: 91
- scalping:volumen: 39
- actividad: 21
- scalping:momentum: 11
- veto:clusters: 10
- sin_velas: 6
- scalping:no_cubre_costos: 6
- veto:concentracion: 5
- no_trade: 5
- clase_C:debil: 3
- sin_precio: 3
- ventaja: 2
