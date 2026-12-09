# Mesa CEO v2 — Dashboard
Última ejecución: 2026-12-09 14:55 (hora de Lima) · ronda 12 · última ronda procesada 12

## Estado del sistema
- Estado de la mesa: **ACTIVA**
- Modo: **PAPEL** (real solo con MODO=real + secreto SOLANA_PRIVATE_KEY)
- PAUSA (sin entradas): no · STOP TOTAL: no · Pausa del Tesorero: no
- Orden pendiente de confirmar: ninguna
- Incidencias de la ronda: ninguna

## Capital (tope total $15 incluida la reserva de SOL)
- **Capital total (patrimonio): $14.974** = USDC + reserva SOL + valor conservador de posiciones (cotización de venta de Jupiter − costo de salida)
- USDC disponible: $13.138
- Reserva SOL: 0.03 SOL ≈ $1.837
- Posiciones (valor conservador): $0.000

## P&L y riesgo
- Hoy: realizado $+0.000 · operaciones 0/20 · fallidas 0
- Total realizado: **$+0.000** · no realizado: **$+0.000**
- Riesgo restante hoy: $2.00 antes del bloqueo · STOP TOTAL si patrimonio ≤ $10
- Drawdown máx: 0.3% · actual 0.2%
- Operaciones cerradas: 0 · ganadoras 0 · perdedoras 0 · órdenes fallidas/expiradas 0

## Costos acumulados (por separado; el monto cotizado NO es el recibido)
| Concepto | USD |
|---|---|
| Comisión de red | 0.00000 |
| Priority fee | 0.00000 |
| Slippage (medido; en papel = 0, no existe fill real) | 0.00000 |
| Price impact (ya incluido en la cotización) | 0.00000 |
| Apertura de cuenta de token (renta) | 0.00000 |
| Renta recuperada al cerrar cuenta | 0.00000 |
| **Total entrada** | 0.00000 |
| **Total salida** | 0.00000 |

## Benchmark (papel, mismas cotizaciones reales de Jupiter)
- Compra al azar (0 cerradas): $+0.000 · mantener SOL (sobre $15): $-0.103 (SOL $62.07 → $61.65)

## Posiciones abiertas
Ninguna.

## Operaciones cerradas (scalping) — P&L neto tras costos y duración
Ninguna todavía.

## Criptomonedas operadas y capital invertido
- **Capital invertido ahora: $0.000** en 0 posición(es) · disponible en USDC: $13.138
Ninguna todavía.

Categorías de los candidatos explorados (si no hay dato: desconocida): memecoin 46, desconocida 12, defi 1, ia 1

## Candidatos de la ronda
UBF(solana), ABR(solana)

## Veredictos del Guardián
- UBF: **CHALLENGED** — sin riesgos críticos (alertas: rugcheck_score_mod)
- ABR: **REJECTED** — posible honeypot: compras h1=3331/h6=20457 y 0 ventas (DEX pumpswap)
- UEI: **REJECTED** — 9 wallets del top10 con 1.507%-1.518% del supply (porcentaje casi idéntico: patrón de wallets controladas)
- TOWN: **REJECTED** — 3 wallets del top10 con 1.780%-1.791% del supply (porcentaje casi idéntico: patrón de wallets controladas)
- ALM: **CHALLENGED** — sin riesgos críticos (alertas: concentracion_mod, clusters_mod)
- RUMORS: **CLEARED** — sin riesgos críticos
- GOLD: **REJECTED** — wallet no-LP con 66.0% del supply (> 20%); top 10 (sin LP) con 95.3% del supply (> 60%: riesgo alto)
- CBUCKS: **CHALLENGED** — sin riesgos críticos (alertas: concentracion_mod, clusters_mod)

## Decisiones (puntaje / NO TRADE / Tesorero / Ejecutor)
Ninguna.

## Rechazos de hoy por motivo
- liquidez: 597
- volumen: 46
- mcap: 39
- scalping:volumen: 13
- scalping:sin_velas_1m: 9
- sin_velas: 6
- veto:clusters: 5
- actividad: 4
- veto:concentracion: 3
- clase_C:debil: 3
- ventaja: 2
- no_trade: 2
- scalping:momentum: 2
- veto:mint: 2
- sin_datos: 1
