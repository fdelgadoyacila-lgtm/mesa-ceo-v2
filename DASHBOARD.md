# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-10 03:32 (hora de Lima) · ronda 181 · última ronda procesada 181

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $15.525** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $13.721
- Reserva SOL: 0.03 SOL ≈ $1.804
- Posiciones (valor conservador): $0.000

## P&L y riesgo
- Hoy: realizado $+0.000 · operaciones 0 (sin límite diario) · fallidas 0
- Total realizado: **$+0.583** · no realizado: **$+0.000**
- Bloqueo de pérdida diaria: DESACTIVADO en papel (Fabian 2026-12-10) · STOP TOTAL si patrimonio ≤ $10
- Entradas forzadas (papel): si pasan 5 min sin abrir posición y hay cupo, se abre la mejor candidata con cotización real de compra y venta · última entrada: 19:02:10 (Lima)
- Bucle del job: sin datos
- Último intento forzado: ninguno todavía
- Drawdown máx: 4.8% · actual 4.5%
- Operaciones cerradas: 10 · ganadoras 3 · perdedoras 7 · órdenes fallidas/expiradas 1

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.00933 |
| Priority fee | 0.19598 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 0.49167 |
| Apertura de cuenta de token (renta) | 1.26799 |
| Renta recuperada al cerrar cuenta | 1.26799 |
| **Total entrada** | 1.69842 |
| **Total salida** | -1.00145 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (10 cerradas): $-10.002 · mantener SOL (sobre $15): $-0.482 (SOL $62.07 → $60.08)

## Posiciones abiertas
Ninguna.

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
| Token | Abierta (Lima) | Cerrada (Lima) | Duración | P&L neto $ | Costos pagados $ | Motivo de salida | Modo |
|---|---|---|---|---|---|---|---|
| TripleT | 19:02:10 | 19:10:12 | 8.0 min | -0.0775 | 0.1517 | tiempo máximo 5 min (8.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| VINE | 18:49:27 | 18:57:33 | 8.1 min | -0.0602 | 0.1434 | tiempo máximo 5 min (8.1 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| Clownflare | 18:34:03 | 18:37:24 | 3.3 min | -0.1948 | 0.1527 | stop pre-compra -5.0%: P&L neto -5.58% | PAPEL (fill simulado con cotización real de Jupiter) |
| CATE | 18:18:08 | 18:26:03 | 7.9 min | -0.0502 | 0.1522 | tiempo máximo 5 min (7.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| TWO | 18:18:08 | 18:22:01 | 3.9 min | -0.2851 | 0.1521 | stop pre-compra -5.0%: P&L neto -5.69% | PAPEL (fill simulado con cotización real de Jupiter) |
| STONK | 17:45:10 | 17:54:03 | 8.9 min | -0.0078 | 0.1414 | tiempo máximo 5 min (8.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| JOSE | 17:45:10 | 17:54:03 | 8.9 min | +0.7444 | 0.1381 | objetivo neto alcanzado: P&L neto $+0.7475 >= objetivo neto $0.1088 | PAPEL (fill simulado con cotización real de Jupiter) |
| TripleT | 17:33:10 | 17:41:04 | 7.9 min | +0.0163 | 0.1528 | tiempo máximo 5 min (7.9 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| TWO | 17:21:03 | 17:29:04 | 8.0 min | +0.5406 | 0.1525 | objetivo neto alcanzado: P&L neto $+0.5409 >= objetivo neto $0.0327 | PAPEL (fill simulado con cotización real de Jupiter) |
| mihao | 16:58:25 | 17:06:25 | 8.0 min | -0.0421 | 0.1363 | tiempo máximo 5 min (8.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |

## Criptomonedas operadas y capital invertido
- **Capital invertido ahora: $0.000** en 0 posición(es) · disponible en USDC: $13.721
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| TWO (`7jHGjf…`) | memecoin | 2 | 2 | 8.780 | 9.087 |
| TripleT (`J8PSdN…`) | memecoin | 2 | 2 | 7.960 | 7.949 |
| CATE (`Ai66LH…`) | memecoin | 1 | 1 | 4.800 | 4.776 |
| VINE (`6AJcP7…`) | memecoin | 1 | 1 | 4.720 | 4.676 |
| JOSE (`nHNRQx…`) | desconocida | 1 | 1 | 4.660 | 5.416 |
| STONK (`6GmAFS…`) | desconocida | 1 | 1 | 4.580 | 4.587 |
| mihao (`4CxjZy…`) | memecoin | 1 | 1 | 4.500 | 4.468 |
| Clownflare (`8Tb6Gx…`) | memecoin | 1 | 1 | 3.350 | 3.181 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 76, desconocida 25, consolidado 4, ia 1, gaming 1

## Candidatos de la ronda
QTC(solana), USELESS(solana)

## Veredictos del Guardián
- QTC: **REJECTED** — wallet no-LP con 91.7% del supply (> 20%); top 10 (sin LP) con 98.4% del supply (> 60%: riesgo alto); RugCheck score 67 > 60
- USELESS: **CHALLENGED** — sin riesgos críticos (alertas: top10_moderado)
- CATE: **CLEARED** — sin riesgos críticos
- Fartcoin: **CLEARED** — sin riesgos críticos
- SHRINCS: **CHALLENGED** — sin riesgos críticos (alertas: clusters_mod)
- Pois: **CLEARED** — sin riesgos críticos

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
Ninguna.

## Rechazos de hoy por motivo
- liquidez: 1937
- mcap: 197
- volumen: 160
- sin_precio: 31
- veto:concentracion: 10
- scalping:sin_velas_1m: 6
- veto:clusters: 5
- actividad: 3
- veto:lp_libre: 3
- scalping:volumen: 2
- veto:clusters_mod: 1
- scalping:no_cubre_costos: 1
- veto:mint: 1
- veto:sin_ventas: 1
