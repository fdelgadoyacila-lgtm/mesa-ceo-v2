# Prueba Jupiter — 2026-12-09 12:23:02 (Lima)

Wallet pública simulada (sin firma, nada enviado): `CBEADkb8TZAXHjVE3zwad4L995GZE7rJcacJ7asebkVG`

## Cotizaciones reales
| Par | Entra | Sale | Mínimo | Impacto % | Ruta |
|---|---|---|---|---|---|
| 0.01 SOL -> USDC | 0.01 | 0.618004 | 0.611824 | 0.0000 | Meteora DLMM |
| 0.01 SOL -> WIF | 0.01 | 5.366069 | 5.205087 | 0.0000 | Meteora DLMM, Scorch, Whirlpool |
| 5 USDC -> WIF | 5 | 43.377568 | 42.076241 | 0.0000 | Byreal, BisonFi, Whirlpool |
| 1 WIF -> USDC | 1 | 0.115254 | 0.111797 | 0.3335 | Whirlpool, Whirlpool, Meteora DLMM |

## Simulaciones (simulateTransaction, sigVerify=false, replaceRecentBlockhash=true)
- **COMPRA 5 USDC -> WIF**: simulación PASA · verificación anti-transferencias ACEPTADA · recibiría (simulado) 43.35316 · CU 195446 · prioridad 199999 lamports
  - últimos logs: Program TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA invoke [2] | Program TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA consumed 76 of 44953 compute units | Program TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA success | Program JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4 consumed 195146 of 239896 compute units | Program return: JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4 SISVAgAAAAA= | Program JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4 success
- **VENTA 1 WIF -> USDC**: simulación PASA · verificación anti-transferencias ACEPTADA · recibiría (simulado) 0.115033 · CU 148657 · prioridad 878 lamports
  - últimos logs: Program TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA invoke [2] | Program TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA consumed 76 of 35498 compute units | Program TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA success | Program JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4 consumed 148357 of 183652 compute units | Program return: JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4 WcEBAAAAAAA= | Program JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4 success
