# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-09 17:17 (hora de Lima) · ronda 38 · última ronda procesada 38

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $14.957** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $13.096
- Reserva SOL: 0.03 SOL ≈ $1.861
- Posiciones (valor conservador): $0.000

## P&L y riesgo
- Hoy: realizado $-0.042 · operaciones 2/20 · fallidas 1
- Total realizado: **$-0.042** · no realizado: **$+0.000**
- Riesgo restante hoy: $1.96 antes del bloqueo · STOP TOTAL si patrimonio ≤ $10
- Drawdown máx: 1.6% · actual 0.3%
- Operaciones cerradas: 1 · ganadoras 0 · perdedoras 1 · órdenes fallidas/expiradas 2

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.00093 |
| Priority fee | 0.00915 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 0.01466 |
| Apertura de cuenta de token (renta) | 0.12622 |
| Renta recuperada al cerrar cuenta | 0.12622 |
| **Total entrada** | 0.14454 |
| **Total salida** | -0.11980 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (1 cerradas): $-0.016 · mantener SOL (sobre $15): $-0.018 (SOL $62.07 → $62.00)

## Posiciones abiertas
Ninguna.

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
| Token | Abierta (Lima) | Cerrada (Lima) | Duración | P&L neto $ | Costos pagados $ | Motivo de salida | Modo |
|---|---|---|---|---|---|---|---|
| mihao | 16:58:25 | 17:06:25 | 8.0 min | -0.0421 | 0.1363 | tiempo máximo 5 min (8.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |

## Criptomonedas operadas y capital invertido
- **Capital invertido ahora: $0.000** en 0 posición(es) · disponible en USDC: $13.096
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| mihao (`4CxjZy…`) | memecoin | 1 | 1 | 4.500 | 4.468 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 59, desconocida 23, consolidado 2, ia 2, defi 1

## Candidatos de la ronda
TWO(solana), Pois(solana)

## Veredictos del Guardián
- TWO: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- Pois: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- AU79: **CHALLENGED** — sin riesgos críticos (alertas: rugcheck_score_mod)
- UBF: **CHALLENGED** — sin riesgos críticos (alertas: rugcheck_score_mod)
- SI: **CLEARED** — sin riesgos críticos

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
- TWO: **NO TRADE** — datos en conflicto: Jupiter $0.000574708 vs DEX $0.000522853 (10%)

## Rechazos de hoy por motivo
- liquidez: 1715
- mcap: 161
- volumen: 87
- scalping:sin_velas_1m: 71
- scalping:volumen: 38
- actividad: 19
- scalping:momentum: 9
- sin_velas: 6
- veto:clusters: 6
- veto:concentracion: 5
- clase_C:debil: 3
- no_trade: 3
- ventaja: 2
- veto:mint: 2
- scalping:no_cubre_costos: 2
