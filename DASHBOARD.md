# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-09 17:05 (hora de Lima) · ronda 35 · última ronda procesada 35

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $14.830** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $8.506
- Reserva SOL: 0.03 SOL ≈ $1.856
- Posiciones (valor conservador): $4.467

## P&L y riesgo
- Hoy: realizado $+0.000 · operaciones 1/20 · fallidas 1
- Total realizado: **$+0.000** · no realizado: **$-0.159**
- Riesgo restante hoy: $2.00 antes del bloqueo · STOP TOTAL si patrimonio ≤ $10
- Drawdown máx: 1.6% · actual 1.2%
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
- Compra al azar (0 cerradas): $+0.000 · mantener SOL (sobre $15): $-0.038 (SOL $62.07 → $61.92)

## Posiciones abiertas
| Token | Costo $ | Valor venta Jupiter $ | P&L neto | Tiempo abierta | Máx | Stop pre-compra | Objetivo neto $ | Liquidez | Estado |
|---|---|---|---|---|---|---|---|---|---|
| mihao | 4.631 | 4.472 | -0.83% | 6.9 min | 5 min | 0.00275219 (-1.5%) | 0.0751 | $206,322 | ok |

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
Ninguna todavía.

## Criptomonedas operadas y capital invertido
- **Capital invertido ahora: $4.631** en 1 posición(es) · disponible en USDC: $8.506
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| mihao (`4CxjZy…`) | memecoin | 1 | 0 | 4.500 | 0.000 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 51, desconocida 19, consolidado 2, gaming 1

## Candidatos de la ronda
GABERIL(solana), TWO(solana)

## Veredictos del Guardián
- GABERIL: **REJECTED** — wallet no-LP con 80.1% del supply (> 20%); top 10 (sin LP) con 97.8% del supply (> 60%: riesgo alto)
- TWO: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- CBUCKS: **CHALLENGED** — sin riesgos críticos (alertas: concentracion_mod, clusters_mod)
- JOB: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- CATE: **CLEARED** — sin riesgos críticos
- Fartcoin: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod, rugcheck_score_mod)

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
Ninguna.

## Rechazos de hoy por motivo
- liquidez: 1557
- mcap: 147
- volumen: 77
- scalping:sin_velas_1m: 62
- scalping:volumen: 38
- actividad: 18
- scalping:momentum: 9
- sin_velas: 6
- veto:clusters: 6
- veto:concentracion: 5
- clase_C:debil: 3
- ventaja: 2
- no_trade: 2
- veto:mint: 2
- scalping:no_cubre_costos: 2
