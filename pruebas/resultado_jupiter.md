# Prueba Jupiter — 2026-12-09 12:34:10 (Lima)

Wallet pública simulada (sin firma, nada enviado): `CBEADkb8TZAXHjVE3zwad4L995GZE7rJcacJ7asebkVG`

## Cotizaciones reales
| Par | Entra | Sale | Mínimo | Impacto % | Ruta |
|---|---|---|---|---|---|
| 0.01 SOL -> USDC | 0.01 | 0.617308 | 0.611135 | 0.0000 | Meteora DLMM |
| 0.01 SOL -> WIF | 0.01 | 5.398901 | 5.236934 | 0.1377 | Whirlpool |
| 5 USDC -> WIF | 5 | 43.734082 | 42.422060 | 0.1615 | PancakeSwap, Whirlpool |
| 1 WIF -> USDC | 1 | 0.114289 | 0.110861 | 0.0000 | Whirlpool, Meteora DLMM |

## Simulaciones (simulateTransaction, sigVerify=false, replaceRecentBlockhash=true)
- **COMPRA 5 USDC -> WIF**: simulación PASA · verificación anti-transferencias ACEPTADA · recibiría (simulado) 43.725743 · CU 100792 · prioridad 30999 lamports
  - últimos logs: Program TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA invoke [2] | Program TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA consumed 76 of 25454 compute units | Program TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA success | Program JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4 consumed 100492 of 125743 compute units | Program return: JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4 rzObAgAAAAA= | Program JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4 success
- **VENTA 1 WIF -> USDC**: simulación PASA · verificación anti-transferencias ACEPTADA · recibiría (simulado) 0.114185 · CU 83439 · prioridad 1003 lamports
  - últimos logs: Program TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA invoke [2] | Program TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA consumed 76 of 14109 compute units | Program TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA success | Program JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4 consumed 83139 of 97045 compute units | Program return: JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4 Cb4BAAAAAAA= | Program JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4 success
