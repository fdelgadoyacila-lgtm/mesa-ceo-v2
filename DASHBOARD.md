# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-10 03:59 (hora de Lima) · ronda 185 · última ronda procesada 185

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $14.701** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $5.254
- Reserva SOL: 0.03 SOL ≈ $1.788
- Posiciones (valor conservador): $7.659

## P&L y riesgo
- Hoy: realizado $-0.390 · operaciones 10 (sin límite diario) · fallidas 0
- Total realizado: **$+0.194** · no realizado: **$-0.418**
- Bloqueo de pérdida diaria: DESACTIVADO en papel (Fabian 2026-12-10) · STOP TOTAL si patrimonio ≤ $10
- Entradas forzadas (papel): si pasan 5 min sin abrir posición y hay cupo, se abre la mejor candidata con cotización real de compra y venta · última entrada: 03:57:55 (Lima)
- Bucle del job: 2026-12-10 03:59:48 · 1 revisiones · 1 búsquedas de entradas · error: ninguno
- Último intento forzado: ninguno todavía
- Drawdown máx: 7.6% · actual 7.6%
- Operaciones cerradas: 14 · ganadoras 3 · perdedoras 11 · órdenes fallidas/expiradas 1

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.01351 |
| Priority fee | 0.27831 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 0.68938 |
| Apertura de cuenta de token (renta) | 1.99944 |
| Renta recuperada al cerrar cuenta | 1.75651 |
| **Total entrada** | 2.65168 |
| **Total salida** | -1.42755 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (14 cerradas): $-12.949 · mantener SOL (sobre $15): $-0.595 (SOL $62.07 → $59.61)

## Posiciones abiertas
| Token | Costo $ | Valor venta Jupiter $ | P&L neto | Tiempo abierta | Máx | Stop pre-compra | Objetivo neto $ | Liquidez | Estado |
|---|---|---|---|---|---|---|---|---|---|
| CATE | 4.663 | 0.000 | +0.00% | 1.9 min | 5 min | 0.0191923 (-1.5%) | 0.0434 | $1,264,856 | ok |
| PINO | 3.414 | 0.000 | +0.00% | 1.9 min | 5 min | 0.00146953 (-5.0%) | 0.0295 | $94,835 | ok |

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
| Token | Abierta (Lima) | Cerrada (Lima) | Duración | P&L neto $ | Costos pagados $ | Motivo de salida | Modo |
|---|---|---|---|---|---|---|---|
| mihao | 03:50:53 | 03:57:55 | 7.0 min | -0.0693 | 0.1309 | tiempo máximo 5 min (7.0 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| QEPE | 03:44:07 | 03:50:53 | 6.8 min | -0.0892 | 0.1355 | tiempo máximo 5 min (6.8 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| RUMORS | 03:36:55 | 03:44:07 | 7.2 min | -0.1507 | 0.1473 | tiempo máximo 5 min (7.2 min desde la entrada): cierre | PAPEL (fill simulado con cotización real de Jupiter) |
| TripleT | 03:36:55 | 03:40:08 | 3.2 min | -0.0807 | 0.1472 | stop pre-compra -1.5%: P&L neto -1.70% | PAPEL (fill simulado con cotización real de Jupiter) |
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
- **Capital invertido ahora: $8.077** en 2 posición(es) · disponible en USDC: $5.254
| Token | Categoría | Compras | Ventas | Comprado $ | Vendido $ |
|---|---|---|---|---|---|
| TripleT (`J8PSdN…`) | memecoin | 3 | 3 | 12.560 | 12.494 |
| CATE (`Ai66LH…`) | memecoin | 2 | 1 | 9.340 | 4.776 |
| mihao (`4CxjZy…`) | memecoin | 2 | 2 | 9.060 | 8.968 |
| TWO (`7jHGjf…`) | memecoin | 2 | 2 | 8.780 | 9.087 |
| VINE (`6AJcP7…`) | memecoin | 1 | 1 | 4.720 | 4.676 |
| JOSE (`nHNRQx…`) | desconocida | 1 | 1 | 4.660 | 5.416 |
| STONK (`6GmAFS…`) | desconocida | 1 | 1 | 4.580 | 4.587 |
| Clownflare (`8Tb6Gx…`) | memecoin | 1 | 1 | 3.350 | 3.181 |
| RUMORS (`CV8u67…`) | memecoin | 1 | 1 | 3.330 | 3.204 |
| PINO (`6d9fD5…`) | memecoin | 1 | 0 | 3.280 | 0.000 |
| QEPE (`A5uLjx…`) | desconocida | 1 | 1 | 2.780 | 2.704 |

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 49, desconocida 15, consolidado 2, ia 1

## Candidatos de la ronda
ninguno

## Veredictos del Guardián
Sin revisiones esta ronda.

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
- CATE: **COMPRA $4.54 (papel)** — puntaje 68.9
- PINO: **COMPRA $3.28 (papel)** — puntaje 76.0

## Rechazos de hoy por motivo
- liquidez: 2069
- mcap: 205
- volumen: 167
- sin_precio: 34
- veto:concentracion: 10
- scalping:sin_velas_1m: 6
- veto:clusters: 5
- veto:lp_libre: 4
- actividad: 3
- scalping:volumen: 2
- veto:mint: 2
- veto:clusters_mod: 1
- scalping:no_cubre_costos: 1
- veto:sin_ventas: 1

## Alertas de la ronda
- **VENTA EJECUTADA (papel)** — mihao `4CxjZyMNoF1p6eXHXHv1TWpS2X47CuUmLwtGe18spump` · recibido neto $4.6154 · P&L neto $-0.0693 · motivo: tiempo máximo 5 min (7.0 min desde la entrada): cierre
- **COMPRA EJECUTADA (papel)** — CATE `Ai66LHZG9MCzg1WKdawwqduVAXpNDUuV8M3uyq5ppump` · $4.54 USDC · 233.181255 tokens · costos $0.1233 · puntaje 68.9 · Guardián CLEARED · categoría memecoin
- **COMPRA EJECUTADA (papel)** — PINO `6d9fD5SxvN4DAG4SHQD8pebm8TM6XeSbYezPDjdapump` · $3.28 USDC · 2087.413294 tokens · costos $0.1337 · puntaje 76.0 · Guardián CHALLENGED · categoría memecoin
