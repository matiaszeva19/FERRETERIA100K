# Conector Automático `COLA_CAPCUT` (Opción 1 — Cero mensajes manuales)

## Flujo diario
1. **CEO en la nube** audita las últimas 24hs de `Indunor`, `Chiche` y `Buddhi`, y deja la orden del día siguiente en `COLA_CAPCUT/PENDIENTES/`.
2. **Matías responde `OK`** en el chat (30 segundos).
3. El CEO mueve la orden a `COLA_CAPCUT/APROBADOS/`.
4. **En tu PC**, `scripts/capcut_watcher.py` detecta el archivo nuevo (vía Google Drive para Escritorio), dispara tu agente CapCut local automáticamente, que **arma el Proyecto Editable + exporta el MP4 final (`1080x1920`, `30fps`, Bitrate Alto) a `COLA_CAPCUT/LISTOS_PARA_REVISAR/`** y mueve la orden terminada a `COLA_CAPCUT/HECHOS/` con su log.
5. **Si querés cambiar algo:** le avisás al CEO en 1 línea (*"cambiá X en el video 2"*), el CEO manda una orden `REVISION` a `COLA_CAPCUT/APROBADOS/` y tu agente local **abre ese mismo proyecto editable, aplica el cambio y re-exporta `_v2.mp4`** a `LISTOS_PARA_REVISAR/`.

## Setup único en Windows (5 minutos)
1. Instalar **Google Drive para Escritorio** y confirmar la ruta de `COLA_CAPCUT` (ej: `G:\Mi unidad\COLA_CAPCUT`).
2. Probar en una terminal (CMD / PowerShell) dentro del repo:
   ```powershell
   python scripts/capcut_watcher.py --base "G:\Mi unidad\COLA_CAPCUT" --cmd "TU_COMANDO_AGENTE {file}" --interval 20
   ```
   *(Ejemplo si usás Claude Code CLI: `--cmd "claude -p \"Lee y ejecuta la orden de edición en {file}\""`)*
3. (Opcional) Crear un archivo `iniciar_vigia.bat` en Inicio de Windows o programarlo en el **Programador de Tareas** al iniciar sesión para que corra siempre solo.

## Nota de Audio en CapCut (UI vs. Automatización)
- El agente de CapCut local **NO necesita tocar botones de la pantalla** para *"Mejorar voz"* ni *"Reducir ruido"* ni *"Estabilización"* ni *"Extraer audio"*: esas funciones quedan **OMITIDAS por estándar** en los 3 clientes.
- **Música de fondo (regla actualizada 24/12/2026):** **NO** dejarla inaudible. Usar **presencia audible y equilibrada** debajo de la voz (`~15%–25%` / `-16 dB a -12 dB` según el track), sin tapar las palabras.
- Si algún crudo puntual tiene ruido fuerte, el editor deja el **Proyecto Editable de CapCut** listo y Matías activa *Reducir ruido / Mejorar voz* en 1 clic solo en ese clip.
