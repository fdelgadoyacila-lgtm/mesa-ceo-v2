# Mesa CEO v2 — Solana + Jupiter (real-ready, hoy en PAPEL)

Motor de trading automático de la Mesa CEO con sus seis roles. **Modo por defecto: `papel`**: usa cotizaciones
**reales** de Jupiter (precio, price impact, ruta, priority fee, renta de cuenta de token) pero **no envía nada a la red**.
El modo `real` solo se activa si la variable `MODO=real` **y** existe el secreto `SOLANA_PRIVATE_KEY`. Hoy no está activado.

## Roles y flujo (nadie aprueba su propio trabajo)
1. **El Cazador** (`cazador.py`): candidatos de GeckoTerminal (trending/new pools) y DexScreener. Etapa actual: solo Solana.
2. **El Investigador** (`investigador.py` + `gobierno.evidencia_en_contra`): hechos, **evidencia en contra** y **condición de invalidación**.
3. **El Gráfico** (`grafico.py`, `estrategias.py`): plan técnico (estrategia sin cambios).
4. **El Termómetro**: `estado/sentimiento.json` (si no hay dato → puntaje neutro).
5. **El Guardián** (`guardian.py`): RugCheck + filtros (holders mín. 100, insiders ≤25%, top10 sin LP ≤50%, score RugCheck) →
   **CLEARED / CHALLENGED / REJECTED**. Rechazos contados por motivo (`estado/rejections.csv`, dashboard).
6. **Puntaje 0–100** (`gobierno.puntaje`): Investigador 25 · Gráfico 30 · Termómetro 15 · liquidez/volumen 30.
   Solo se entra con **≥70 y Guardián CLEARED**. Puntaje y desglose quedan en `registro/eventos.jsonl`.
7. **El Tesorero** (`tesorero.py` + `gobierno.tesorero_revisar`): **solo reduce o rechaza**; bloquea la mesa por pérdida diaria.
8. **El Ejecutor** (`ejecutor/`): **no decide**. Verifica el ticket (token, lado, monto, slippage máx, stop, objetivo,
   aprobación del Guardián y del Tesorero, vigencia de la cotización ≤30 s). Si falta o cambió algo lo **DEVUELVE sin reintentar**.
   Nunca envía una orden mientras la anterior no tenga estado on-chain confirmado.

**Reglas NO TRADE** (`gobierno.no_trade`): sin evidencia, datos en conflicto (DEX vs Jupiter >8%), campos faltantes,
evidencia vencida (>15 min) o API caída ⇒ no se opera (no operar es válido).

## Límites del operador (`config.py` → `LIMITES`, duros en código)
Capital máx **$15** · máx **$5** por operación · máx **2** posiciones · pérdida diaria máx **$2** (bloquea hasta el día siguiente, Lima) ·
slippage/impacto máx **3%** · stop **−15%** · al llegar a **+30%** se activa **trailing 10%** · liquidez mín **$20k** · máx **20** operaciones/día ·
**stop por tiempo**: a las 4 h si el P&L está entre −5% y +5% · **stop total**: si el capital baja a **$10** la mesa se pausa hasta que Fabian autorice ·
capital base **USDC** (compras USDC→token, ventas token→USDC) con **reserva fija de 0.03 SOL** para comisiones que nunca se opera.
En modo real, si la wallet vale más de $16.50 el Ejecutor **se niega a operar** (protege contra usar la wallet principal).

## Ejecución (Jupiter, gratis)
- `ejecutor/jupiter.py`: `cotizar` (lite-api.jup.ag `/swap/v1/quote`), `construir_swap` (`/swap/v1/swap`, priority fee con tope 0.0002 SOL),
  `firmar_y_enviar` (solo modo real; **siempre** pasa antes por la verificación), `confirmar`, `resultado_real` (cantidades efectivas y fee leídas
  de la transacción confirmada), `cerrar_cuenta_vacia` (closeAccount de la cuenta de token propia → la **misma** wallet, recupera ~0.002 SOL).
- `ejecutor/seguridad.py`: **verificación anti-transferencias** antes de firmar. Lista blanca de programas (Compute Budget, System, Token,
  Token-2022, Associated Token, Jupiter v6). Rechaza: SOL/SPL transfer a terceros, closeAccount a terceros, Approve, SetAuthority, MintTo, Burn,
  pagador ajeno, programas desconocidos, y swaps cuyo destino no sea una cuenta propia. Única excepción: closeAccount propio → misma wallet.
- **No existe ninguna función de transferencia, retiro o envío a terceros.** `tests/test_sin_transferencias.py` falla si aparece una.
- Ventas que fallan: solo en salidas, máx. 3 intentos con slippage 3%, 6% y 10%, confirmando el estado on-chain antes de cada reintento.
  Si no se puede vender → posición **ATASCADA** + alerta.
- RPC: `api.mainnet-beta.solana.com` + respaldo `solana-rpc.publicnode.com` (públicos, gratis).

## EXIT y RUG (cada ronda, `salidas.py`)
Valora cada posición con una **cotización real de venta** de Jupiter y vende por stop duro, trailing, stop por tiempo,
**retiro de liquidez** (caída ≥50% vs entrada, DexScreener) o **venta del dev** (≥50% de su saldo, RugCheck). Luego aplica las salidas
del plan del Tesorero (stop del plan, parcial, objetivo, invalidación, time stops).

> ⚠️ **Un stop evaluado cada 5 minutos NO está garantizado.** Entre rondas el precio puede caer en gap, un rug puede vaciar el pool en
> segundos y puede no haber liquidez para vender. Jupiter no ofrece stop-loss on-chain garantizado: el stop es una venta a mercado
> que se intenta en la siguiente ronda. La pérdida real puede ser mayor que −15% (incluso −100%).

## Registro (append-only, versionado)
`registro/eventos.jsonl` (decisiones, puntajes, tickets, cotizaciones, operaciones, salidas, errores, alertas, resumen de cada ronda) ·
`registro/lecciones.jsonl` (supuesto que falló y qué bloquear la próxima vez) · `registro/cuadre_diario.jsonl` (realizado, abierto, comisiones,
órdenes fallidas) · `estado/` (estado.json, journal.csv, rejections.csv, rondas.jsonl, benchmark.json). Se usa JSONL en vez de DuckDB para no
añadir dependencias ni archivos binarios al commit de cada ronda.
**Benchmark en papel** (`benchmark.py`): por cada entrada, compra al azar de un candidato de la misma ronda con el mismo monto, y mantener SOL.
**`DASHBOARD.md`** se regenera en cada ronda.

## GitHub Actions (`.github/workflows/ronda.yml`)
Cron `*/5` + `workflow_dispatch`, `concurrency` (sin solapes), pruebas de seguridad antes de cada ronda, commit de `estado/`, `registro/` y
`DASHBOARD.md`, y alerta por **Issue** (etiqueta `alerta-mesa`; GitHub avisa por email) ante stop, error, bloqueo o posición atascada.

**Avisos honestos:**
- GitHub **puede retrasar u omitir** ejecuciones programadas (sobre todo en horas pico); `*/5` es "como mucho cada 5 min", no garantizado.
- **Repo privado, plan gratis: 2.000 min/mes.** Cada ronda tarda ~1–1,5 min de ronda + ~0,5 min de preparación y GitHub cobra por minuto
  redondeado hacia arriba ⇒ ~2 min por ejecución. Cada 5 min = 288/día ≈ **576 min/día ≈ 17.000 min/mes**: el cupo gratis se acaba en
  **~3,5 días**. Opciones: (a) hacer el repo **público** (minutos ilimitados en runners estándar; el código y el estado quedarían visibles,
  los secretos no), o (b) en privado, bajar a **cada 45 min** (32/día ≈ 1.900 min/mes). Sin método de pago GitHub simplemente detiene
  los workflows al agotar el cupo; con método de pago revisa tu presupuesto de Actions para no generar cobros.

## Pasos para activar el modo real (NO hechos; requieren autorización expresa de Fabian)
1. Crear en Phantom una **wallet nueva** exclusiva para la mesa (nunca la principal).
2. Fondearla con **≤ $15 en USDC + 0.03–0.05 SOL** para comisiones.
3. En GitHub → Settings → Secrets and variables → Actions: secreto **`SOLANA_PRIVATE_KEY`** (clave base58 de esa wallet) y variable
   **`WALLET_PUBKEY`** (su dirección pública).
4. Variable **`MODO=real`**. Para frenar: variable `PAUSA=1` (no compra) o `PAUSA=total` (no compra ni vende), o archivo `PAUSA`.
5. Riesgo de custodia: quien tenga la clave (o acceso de escritura al repo/workflows) puede mover esos fondos. Los secretos de GitHub
   están cifrados, pero un workflow modificado podría leerlos: no des acceso de escritura al repo a nadie y activa 2FA en GitHub.

## Comandos locales
```
pip install -r requirements.txt
python ronda.py --perfil agresivo                       # una ronda (papel)
python -m unittest tests.test_sin_transferencias tests.test_seguridad tests.test_ticket
python pruebas/prueba_jupiter.py                        # cotizaciones reales + simulación on-chain sin firma
python pruebas/prueba_ciclo_papel.py                    # compra+venta en papel con cifras reales de Jupiter
```
El motor original multicadena está documentado en `README_motor_v2.md` (`MESA_CADENAS=todas`).
