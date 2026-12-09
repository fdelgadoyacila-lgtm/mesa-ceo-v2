# Mesa CEO v2 (PAPEL, nunca dinero real / Phantom / transferencias)

Agentes: Eres Jefe (director = ronda.py/loop.py) · El Cazador (cazador.py) · El Guardián (guardian.py) ·
El Investigador (investigador.py) · El Termómetro (sentimiento.json, lo llena la rutina con X) ·
El Gráfico (grafico.py + estrategias.py) · El Tesorero (tesorero.py, clasificar.py, metricas.py).

Flujo de ronda: Cazador (8 cadenas + CoinGecko) → Guardián (RugCheck Solana; GoPlus+honeypot.is EVM; chequeo básico monedas grandes)
→ Investigador → Sentimiento → Gráfico (9 estrategias según régimen BTC) → A/B/C → Tesorero → entradas/salidas.

Comandos (desde /workspace/mesa-ceo/v2):
- Ronda:     python3 ronda.py --perfil agresivo        (última línea CAMBIOS=si|no)
- Precios:   python3 ronda.py --perfil agresivo --precios
- Final:     python3 ronda.py --perfil agresivo --final   (cierra todo, escribe agresivo/informe_final.md)
- Informe:   python3 informe.py --perfil agresivo --min 30
- Bucle:     setsid nohup python3 loop.py --perfil agresivo --horas 24 >> agresivo/loop.log 2>&1 < /dev/null &
- Detener:   touch agresivo/STOP   (o kill $(cat agresivo/loop.pid)); las posiciones quedan abiertas en estado.json
- Reiniciar tras caída del box: el mismo comando del bucle (reutiliza agresivo/meta.json: mismo inicio y fin).

Archivos del perfil agresivo (agresivo/): estado.json, journal.csv, rejections.csv, rondas.jsonl, vetos.jsonl (evidencia de cada veto),
auditorias.md (anti-parálisis), loop.log, ultimo_informe.txt, informe_final.md, meta.json, loop.pid.
Perfil 'normal' (más conservador) usa normal/.
Gas por cadena: estimaciones fijas en config.py (GAS_USD), no consultadas en vivo. Estrategias sin backtest histórico (validación en vivo).
