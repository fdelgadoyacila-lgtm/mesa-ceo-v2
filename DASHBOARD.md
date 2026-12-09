# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-09 17:32 (hora de Lima) · ronda 42 · última ronda procesada 42

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $15.496** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $13.636
- Reserva SOL: 0.03 SOL ≈ $1.860
- Posiciones (valor conservador): $0.000

## P&L y riesgo
- Hoy: realizado $+0.498 · operaciones 4/20 · fallidas 1
- Total realizado: **$+0.498** · no realizado: **$+0.000**
- Riesgo restante hoy: $2.00 antes del bloqueo · STOP TOTAL si patrimonio ≤ $10
- Drawdown máx: 1.7% · actual 0.0%
- Operaciones cerradas: 2 · ganadoras 1 · perdedoras 1 · órdenes fallidas/expiradas 2

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.00186 |
| Priority fee | 0.03398 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 0.04213 |
| Apertura de cuenta de token (renta) | 0.25297 |
| Renta recuperada al cerrar cuenta | 0.25297 |
| **Total entrada** | 0.31150 |
| **Total salida** | -0.23353 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (2 cerradas): $-0.047 · mantener SOL (sobre $15): $+0.029 (SOL $62.07 → $62.19)

## Posiciones abiertas
Ninguna.

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
| Token | Abierta (Lima) | Cerrada (Lima) | Duración | P&L neto $ | Costos pagados $ | Motivo de salida | Modo |
|---|---|---|---|---|---|---|---|
| TWO | 17:21:03 | 17:29:04 | 8.0 min | +0.5406 | 0.1525 | objetivo neto alcanzado: P&L neto $+0.5409 >= objetivo neto $0.0327 | PAPEL (fill simulado con cotización real de Jupiter) |
| mihao | 16:58:25 | 17:06:25 | 8.0 min | -0.0421 | 0.1363 | tiempo máximo 5 min (8.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |

## Criptomonedas operadas y capital invertido
- **Capital invertido ahora: $0.000** en 0 posición(es) · disponible en USDC: $13.636
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| mihao (`4CxjZy…`) | memecoin | 1 | 1 | 4.500 | 4.468 |
| TWO (`7jHGjf…`) | memecoin | 1 | 1 | 3.910 | 4.476 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 57, desconocida 15, consolidado 2, infraestructura 1, ia 1

## Candidatos de la ronda
STONK(solana), TripleT(solana)

## Veredictos del Guardián
- STONK: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- TripleT: **CLEARED** — sin riesgos críticos
- CATE: **CLEARED** — sin riesgos críticos
- Fartcoin: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod, rugcheck_score_mod)
- VINE: **CHALLENGED** — sin riesgos críticos (alertas: concentracion_mod, clusters_mod)

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
Ninguna.

## Rechazos de hoy por motivo
- liquidez: 1914
- mcap: 178
- volumen: 107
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
- **VENTA EJECUTADA (papel)** — TWO `7jHGjfwer6d7eMjvPuHJdxpRxsQk7TDZ7BxVyHEFpump` · recibido neto $4.5901 · P&L neto $+0.5406 · motivo: objetivo neto alcanzado: P&L neto $+0.5409 >= objetivo neto $0.0327
