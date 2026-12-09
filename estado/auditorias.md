## Auditoría de inactividad — ronda 3 — 2026-12-09 14:16:29 (Lima)
Rondas consecutivas sin abrir ni cerrar: 3. Posiciones abiertas: 0/3.

**Qué filtros bloquearon (últimas 3 rondas):**
- liquidez: 134
- volumen: 16
- mcap: 12
- sin_velas: 6
- clase_C:debil: 3
- ventaja: 2
- scalping:volumen: 2
- scalping:sin_velas_1m: 2
- veto:concentracion: 1
- sin_datos_seguridad: 1
- clase_C:costo: 1
- no_trade: 1

**Críticos (NO se tocan):** veto:concentracion (1). Vetos de seguridad (honeypot, mint/freeze, permisos, liquidez insuficiente, concentración extrema, clústeres): intocables.
**Posiblemente demasiado estrictos:** volumen (16), mcap (12), liquidez (134), clase_C:debil (3), sin_velas (6), ventaja (2)

**Ajuste aplicado (nivel 1/3, solo no críticos):** mínimo de volumen 24h y operaciones/h x0.70; R/R mínimo B -0.1 (piso 0.8); score mínimo B -0.5 (piso 4.0); costo máximo +0.5pp; búsqueda ampliada a página 2 de trending desde el nivel 2.
**Alternativas:** rotar a cadenas con menos candidatos, mirar nuevos pools en las 8 cadenas, evaluar estrategias de otro régimen. **Scalping: la antigua puerta de ventaja (El Escéptico) fue sustituida por la comprobación de costos reales de Jupiter: el movimiento restante esperado debe superar todos los costos.** El anti-parálisis solo relaja filtros secundarios de búsqueda; p demostrada con datos reales, EV neto >= 0.15R, R/R neto >= 1.5, confirmación técnica con volumen y liquidez de salida NO se relajan. Si el mercado no da ventaja neta tras costos, la mesa se queda en efectivo (no fabrica operaciones).

