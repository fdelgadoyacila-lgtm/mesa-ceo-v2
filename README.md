# Mesa CEO v2 — SCALPING Solana (especificación definitiva de Fabian, 2026-12-09)

Tenencias de **1 a 5 minutos**. Aplica a papel ahora y a real más adelante (misma mesa, mismos 6 roles en el código, solo Solana).

- **Entradas:** puntaje ≥ 70/100 **y** Guardián CLEARED. Señales con velas de **1 min** (GeckoTerminal): volumen creciente, liquidez ≥ $20k,
  momentum 3 min positivo, compras verificables en 5 min (compras ≥ 5 y > ventas), estructura favorable (≥2 de 3 velas verdes y ruptura o subida en 5 min),
  **ruta real de salida** (Jupiter cotiza la venta). No se compra solo porque sube: si ya subió >15% en 5 min se descarta, y el
  **movimiento restante esperado** (hasta la resistencia previa; en ruptura, rango medio 1m ×2) debe superar **todos los costos + 0.3%**.
- **Costos antes de comprar:** cotización real de compra USDC→token y de venta inmediata token→USDC (incluye price impact y comisión del pool),
  comisión de red ×2, priority fee ×2 (tope configurado), renta de la cuenta de token (se recupera al cerrarla). Se guardan en la posición (`costos_previos`).
- **Al abrir** cada posición guarda: objetivo **neto** tras costos (`objetivo_neto_usd`), stop definido antes de comprar (mínimo de las últimas 5 velas de 1 min,
  acotado 1.5%–5%), invalidación técnica y máximo 5 min.
- **Salidas (100%):** objetivo neto alcanzado (cotización real de venta de Jupiter − costo de salida) · stop pre-compra · invalidación técnica ·
  caída de liquidez ≥30% o el dev vende · **5 min** desde la entrada.
- **Bucle dentro del job:** tras la ronda normal, la ejecución sigue viva hasta 4.5 min desde el inicio (`SCALPING.bucle_max_s`), revisa posiciones
  cada 15 s con cotizaciones nuevas y busca entradas cada 60 s. El estado se guarda tras cada acción. Posiciones con más de 5 min al iniciar se cierran.
  Desactivar: `--sin-bucle` o `MESA_BUCLE=0`.
- **Ventas fallidas:** se consulta el estado on-chain, se recotiza y se reintenta con 3%/6%/10%; si no, ATASCADA + alerta por Issue.
  En papel la venta es un **fill simulado con la cotización real de Jupiter** (registrado así); solo en real hay confirmación on-chain.

# Mesa CEO v2 — Solana + Jupiter (real-ready, hoy en PAPEL)

Motor de trading automático de la Mesa CEO con sus seis roles. **Modo por defecto: `papel`**: usa cotizaciones
**reales** de Jupiter (precio, price impact, ruta, priority fee, renta de cuenta de token) pero **no envía nada a la red**.
El modo `real` solo se activa si la variable `MODO=real` **y** existe el secreto `SOLANA_PRIVATE_KEY`. Hoy no está activado.

## Roles y flujo (nadie aprueba su propio trabajo)
1. **El Cazador** (`cazador.py`): candidatos de GeckoTerminal (trending/new pools) y DexScreener. Etapa actual: solo Solana.
2. **El Investigador** (`investigador.py` + `gobierno.evidencia_en_contra`): hechos, **evidencia en contra** y **condición de invalidación**.
3. **El Gráfico** (`grafico.py`, `estrategias.py`): plan técnico (estrategia sin cambios).
4. **El Termómetro**: `estado/sentimiento.json` (si no hay dato → puntaje neutro).
5. **El Guardián** (`guardian.py`): RugCheck + filtros (holders mín. 100, insiders ≤25%, top10 sin LP, score RugCheck) →
   **CLEARED / CHALLENGED / REJECTED**. Top 10: ≤35% bajo (CLEARED posible) · >35% y ≤60% moderado ⇒ CHALLENGED · >60% ⇒ REJECTED (nunca CLEARED). Holders <100 ⇒ REJECTED. **Un dato desconocido (holders, top10, score, RugCheck caído) nunca cuenta como seguro**: ⇒ CHALLENGED o REJECTED. Un puntaje alto nunca anula un rechazo; el Tesorero no autoriza lo que el Guardián no aprobó. Rechazos contados por motivo (`estado/rejections.csv`, dashboard).
6. **Puntaje 0–100** (`gobierno.puntaje`): Investigador 25 · Gráfico 30 · Termómetro 15 · liquidez/volumen 30.
   Solo se entra con **≥70 y Guardián CLEARED**. Puntaje y desglose quedan en `registro/eventos.jsonl`.
7. **El Tesorero** (`tesorero.py` + `gobierno.tesorero_revisar`): **solo reduce o rechaza**; bloquea la mesa por pérdida diaria.
8. **El Ejecutor** (`ejecutor/`): **no decide**. Verifica el ticket (token, lado, monto, slippage máx, stop, objetivo,
   aprobación del Guardián y del Tesorero, vigencia de la cotización ≤30 s). Si falta o cambió algo lo **DEVUELVE sin reintentar**.
   Nunca envía una orden mientras la anterior no tenga estado on-chain confirmado.

**Reglas NO TRADE** (`gobierno.no_trade`): sin evidencia, datos en conflicto (DEX vs Jupiter >8%), campos faltantes,
evidencia vencida (>15 min) o API caída ⇒ no se opera (no operar es válido).

## Límites del operador (`config.py` → `LIMITES`, duros en código)
Capital máx **$15** · máx **$5** por operación · máx **3** posiciones · pérdida diaria máx **$2** (bloquea hasta el día siguiente, Lima) ·
slippage/impacto máx **3%** · liquidez mín **$20k** · máx **20** operaciones/día · puntaje mín **70** y Guardián **CLEARED** ·
**stop total**: si el capital baja a **$10** la mesa se pausa hasta que Fabian autorice ·
capital base **USDC** (compras USDC→token, ventas token→USDC). **El tope de $15 INCLUYE la reserva de SOL (0.03 SOL, nunca se opera)**: el USDC operativo es ≈ $15 − reserva; si la reserva no cabe, no se opera. Patrimonio = USDC + reserva SOL + valor conservador de las posiciones (cotización real de venta de Jupiter − costo de salida). El capital nunca aumenta solo.
**PAUSA** (variable/archivo `PAUSA`): sin nuevas entradas, las salidas siguen. **STOP TOTAL** (patrimonio ≤ $10 o variable `STOP_TOTAL`): queda en el estado, sin nuevas entradas hasta que Fabian lo borre; es un mecanismo separado.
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

> ⚠️ **Un stop evaluado cada 15 s (bucle) / 5 min (cron) NO está garantizado.** Entre rondas el precio puede caer en gap, un rug puede vaciar el pool en
> segundos y puede no haber liquidez para vender. Jupiter no ofrece stop-loss on-chain garantizado: el stop es una venta a mercado
> que se intenta en la siguiente revisión. La pérdida real puede ser mayor que el stop pre-compra (incluso −100%).

## Registro (append-only, versionado)
`registro/eventos.jsonl` (en la rama `estado`; decisiones, puntajes, tickets, cotizaciones, operaciones, salidas, errores, alertas, resumen de cada ronda) ·
`registro/lecciones.jsonl` (supuesto que falló y qué bloquear la próxima vez) · `registro/cuadre_diario.jsonl` (realizado, abierto, comisiones,
órdenes fallidas) · `estado/` (estado.json, journal.csv, rejections.csv, rondas.jsonl, benchmark.json). Costos por separado (comisión de red, priority fee, slippage, price impact, apertura de cuenta de token, renta recuperada, totales de entrada/salida) en cada evento `operacion`/`salida` y en el dashboard; en papel el 'monto recibido' es `null` (solo existe la cotización). Se usa JSONL en vez de DuckDB para no
añadir dependencias ni archivos binarios.
**Benchmark en papel** (`benchmark.py`): por cada entrada, compra al azar de un candidato de la misma ronda con el mismo monto, y mantener SOL.
**`DASHBOARD.md`** se regenera en cada ronda.

## Decisiones de Fabian (12:49)
- **Cazador, solo Solana, todas las categorías:** trending y pools nuevos de GeckoTerminal, top pools por **volumen** de GeckoTerminal
  (páginas 1→2→3 rotando cada ronda), listados de DexScreener y **búsqueda por categoría** en DexScreener (memecoin, defi, ia, gaming,
  infraestructura, consolidado; una por ronda). La penalización de rotación (`vistos`) evita quedarse con los mismos. La **categoría**
  se registra solo si hay dato (etiquetas de DexScreener, palabras del nombre/símbolo, o "consolidado" = pool >30 días y >$1M de liquidez);
  si no, `desconocida`. El origen de la exploración no suma puntaje: **no se compra por popularidad**.
- **Máximo 3 posiciones abiertas**, cada una de un activo distinto: no se recompra un token con posición abierta (Tesorero y Ejecutor).
  Al cerrar, el USDC vuelve al disponible y se puede reinvertir dentro del tope de $15 (incluida la reserva de SOL).
  Nota: sigue vigente el límite de correlación de la estrategia (máx. 2 posiciones del mismo sector y 1 por narrativa), así que 3 posiciones
  solo se alcanzan con activos de sectores distintos.
- ~~Cierre parcial +30% / trailing 10% / stop −15% / stop por tiempo 4 h~~: **eliminados** (contradecían el scalping).
- **Alertas por Issue** también para **compra ejecutada** y **venta (parcial o total) ejecutada**.
- **Dashboard:** criptomonedas operadas (compras/ventas y montos) y capital invertido.

## GitHub Actions (`.github/workflows/ronda.yml`)
Cron `*/5` + `workflow_dispatch`, `concurrency` (sin solapes), todos los tests antes de cada ronda. **El estado vive en la rama `estado`** (no en `main`): `estado/`, `registro/` y `DASHBOARD.md`, con escritura atómica (tmp+fsync+replace), `ultima_ronda_procesada`, marcador `ronda_en_curso` y recuperación de la orden pendiente tras un fallo, e idempotencia por id de orden único (`C-R<ronda>-<mint>`, `V-R<ronda>-…`). Alertas por **Issue** (etiqueta `alerta-mesa`; GitHub avisa por email): stop ejecutado, error crítico, pérdida diaria, capital mínimo/STOP TOTAL, posición atascada, problemas de conexión, fallo de persistencia y kill switch.

**Avisos honestos:**
- GitHub **puede retrasar u omitir** ejecuciones programadas (sobre todo en horas pico); `*/5` es "como mucho cada 5 min", no garantizado.
- **Repo privado, plan gratis: 2.000 min/mes.** Cada ronda tarda ~1–1,5 min de ronda + ~0,5 min de preparación y GitHub cobra por minuto
  redondeado hacia arriba ⇒ ~2 min por ejecución. Cada 5 min = 288/día ≈ **576 min/día ≈ 17.000 min/mes**: el cupo gratis se acaba en
  **~3,5 días**. Opciones: (a) hacer el repo **público** (minutos ilimitados en runners estándar; el código y el estado quedarían visibles,
  los secretos no), o (b) en privado, bajar a **cada 45 min** (32/día ≈ 1.900 min/mes). Sin método de pago GitHub simplemente detiene
  los workflows al agotar el cupo; con método de pago revisa tu presupuesto de Actions para no generar cobros.

## Pasos para activar el modo real (NO hechos; requieren autorización expresa de Fabian)
0. (Antes de todo) el push del código a `main`, ver abajo.
1. Crear en Phantom una **wallet nueva** exclusiva para la mesa (nunca la principal).
2. Fondearla con **≤ $15 de valor total, INCLUYENDO ≥0.03 SOL de reserva** (p. ej. ≈ $13 en USDC + 0.03 SOL).
3. En GitHub → Settings → Secrets and variables → Actions: secreto **`SOLANA_PRIVATE_KEY`** (clave base58 de esa wallet) y variable
   **`WALLET_PUBKEY`** (su dirección pública).
4. Variable **`MODO=real`**. Para frenar: variable `PAUSA=1` (sin nuevas entradas, las salidas siguen) o `STOP_TOTAL=1`.
5. Riesgo de custodia: quien tenga la clave (o acceso de escritura al repo/workflows) puede mover esos fondos. Los secretos de GitHub
   están cifrados, pero un workflow modificado podría leerlos: no des acceso de escritura al repo a nadie y activa 2FA en GitHub.

## Activar Actions (push pendiente — el repo se queda PRIVADO por ahora)
```
git clone <este bundle>:  git clone mesa-ceo-v2.bundle mesa-ceo-v2 && cd mesa-ceo-v2
git remote add origin https://github.com/fdelgadoyacila-lgtm/mesa-ceo-v2.git
gh auth login            # o un token con permiso de escritura
git push --force-with-lease -u origin main      # reemplaza el README de 60 bytes; la rama `estado` la crea el workflow
```
O con el script `entrega/subir.sh` (usa `GH_TOKEN`, no lo imprime; solo hace el push de main con `--force-with-lease`).
Luego: Settings → Actions → General → Workflow permissions = *Read and write*; Actions → «Mesa CEO v2 - ronda» → *Run workflow*; revisa la rama `estado`.

**Nota de seguridad (si el repo pasa a público):** los secretos de GitHub no se imprimen en los logs (GitHub los enmascara, pero no uses
`echo`/`set -x` sobre ellos); los workflows solo se disparan con `schedule` y `workflow_dispatch`, **no** se usa `pull_request_target` ni se
ejecuta código de PRs de forks.

## Comandos locales
```
pip install -r requirements.txt
python ronda.py --perfil agresivo                       # una ronda (papel)
python -m unittest tests.test_sin_transferencias tests.test_seguridad tests.test_ticket
python pruebas/prueba_jupiter.py                        # cotizaciones reales + simulación on-chain sin firma
python pruebas/prueba_ciclo_papel.py                    # compra+venta en papel con cifras reales de Jupiter
```
El motor original multicadena está documentado en `README_motor_v2.md` (`MESA_CADENAS=todas`).
