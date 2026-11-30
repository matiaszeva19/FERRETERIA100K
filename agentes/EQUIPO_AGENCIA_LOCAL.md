# Arquitectura Real: Fábrica de Hojas de Rodaje para Negocios Locales (3–5 Clientes · USD 0 Extra)

> **Un solo trabajo claro (Use Case #1):** Cada semana, transformar métricas reales + videos virales `+500K` (TikTok/IG) + datos del local en **1 PDF de exactamente 2 hojas ("Hoja Fácil de Rodaje")** listo en Google Drive y Google Docs para grabar 4–6 videos en 20 minutos sin memorizar nada.
>
> **Stack real (USD 0 extra):** **Antigravity** (orquestación y subagentes) + **Apify** (plan gratis) + **Python + Chrome Headless** (PDF validado) + **Google Drive/Docs** + **GitHub**.

---

## 1. Mapa del Equipo (1 Jefe + 4 Agentes Especializados)

```text
[Matías pide la semana del Cliente X]
                 │
                 ▼
     ┌───────────────────────┐
     │  JEFE DE PRODUCCIÓN   │  ← Coordina, valida Quality Gate, controla máx. 2 reintentos
     └───────────┬───────────┘
                 │ (EN PARALELO)
       ┌─────────┴─────────┐
       ▼                   ▼
[1. CAZADOR +500K]   [2. AUDITOR LOCAL]
(Apify TikTok/IG)    (Métricas + Cerebro)
       └─────────┬─────────┘
                 ▼
       [3. GUIONISTA CERO MEMORIA]
       (6 Fichas fáciles + Filtro Anti-IA)
                 │
                 ▼
       [4. CONSTRUCTOR 2 HOJAS]
       (PDF 2 págs exactas + Drive + Docs)
                 │
                 ▼
     [JEFE aprueba y entrega link]
```

---

## 2. Ficha Exacta de Cada Agente

### JEFE DE PRODUCCIÓN (`Agente Maestro Orquestador` — vos solo hablás con él)
- **Trabajo único:** Recibir tu pedido (*"Armame la semana de Indunor"* o *"Armame la semana de Chiche"*), lanzar en paralelo a los Agentes 1 y 2, unir sus insumos, pasarlos al Agente 3 y luego al Agente 4, revisar el **Quality Gate** y entregarte el link del PDF.
- **Regla de Reintentos (LOOPS):** Si un agente falla (ej. Apify se corta o el PDF sale de 3 hojas), el Jefe lee el error, ajusta y ordena reintento. **Máximo 2 reintentos por agente.** Si tras 2 reintentos sigue fallando, avisa claro el error exacto en vez de disimularlo.

### AGENTE 1 — `cazador-virales` (Radar `+500K` en TikTok e Instagram)
- **Trabajo único:** Ejecutar `scripts/cazar_virales.py` para traer videos probados arriba de `+500K` vistas del nicho y de comercios de mostrador, ordenados por **Guardados + Compartidos**.
- **Herramientas:** `scripts/cazar_virales.py` (Apify), `inputs/referentes/banco_outliers_500k.md`.
- **Input:** Hashtags del rubro + cuentas referentes del cliente.
- **Definition of Done (Entregable):** Lista de 3 a 5 links reales `+500K` con vistas, guardados, compartidos y 1 línea de qué idea clonar.
- **Estándar de Calidad:** 100% links reales y verificados por Apify; mínimo 2 ideas aplicables a mostrador en 20s.
- **LO QUE NUNCA HACE:** Nunca inventa números ni links; **NUNCA incluye ASMR**; nunca trae memes genéricos que no venden.

### AGENTE 2 — `auditor-local` (Cerebro, Métricas y Elección de Temas)
- **Trabajo único:** Leer el `cerebro/` del cliente + sus últimas métricas (`inputs/metricas/` + qué funcionó en Trial Reels) para definir qué productos rotan esta semana y cuáles NO repetir.
- **Herramientas:** `cerebro/`, `inputs/metricas/`, `produccion/grillas/`.
- **Input:** Carpeta del cliente + métricas de la semana pasada (vistas, guardados, compartidos, mensajes de WhatsApp).
- **Definition of Done (Entregable):** Diagnóstico de 5 líneas ("qué repetir / qué cortar") + lista cerrada de 4–6 productos/temas sin repetición con la semana anterior.
- **Estándar de Calidad:** Todo producto y precio/promo debe existir en `cerebro/`; respeta el mix del negocio (en Indunor: 60–70% mayorista/oficio + 30–40% minorista).
- **LO QUE NUNCA HACE:** Nunca inventa precios ni stock; nunca promete "venta por mayor" si `cerebro/` no confirma ese producto; nunca repite el mismo producto dos semanas seguidas.

### AGENTE 3 — `guionista-cero-memoria` (Redactor de Fichas de Mostrador)
- **Trabajo único:** Combinar los temas del Agente 2 + los 2 mejores formatos `+500K` del Agente 1 en un JSON cerrado listo para armar las 4–6 tarjetas de la Hoja Fácil de Rodaje.
- **Herramientas:** `MEMORY.md`, `cerebro/03_estilo_creador_y_produccion.md`, skills de hooks/guiones.
- **Input:** Lista cerrada de temas (Agente 2) + top 2 estructuras virales (Agente 1).
- **Definition of Done (Entregable):** Archivo JSON estructurado (`titulo_capcut` ≤12 palabras, `seg0`, 2 preguntas desde atrás de cámara, `mostra`, 3 pastillas cortas de datos, `cierre` para compartidos/guardados/WhatsApp) + checklist de mostrador.
- **Estándar de Calidad:** Cero párrafos largos para memorizar, cero palabras de bot (Filtro Anti-IA), 1 sola decisión final (cero opciones A/B/C), y etiquetado claro de qué va a **Reel de Prueba (Trial)** vs. **Directo al perfil**.
- **LO QUE NUNCA HACE:** Nunca escribe monólogos para estudiar de memoria; nunca mete carteles gigantes de precio en pantalla; nunca incluye ASMR.

### AGENTE 4 — `constructor-pdf-drive` (Empaquetador 2 Hojas + Drive/Docs)
- **Trabajo único:** Correr `scripts/generar_hoja_2_paginas.py` con el JSON del Agente 3, verificar que el PDF tenga **EXACTAMENTE 2 páginas**, subirlo a Google Drive, actualizar la pestaña del Google Doc vivo y hacer commit/push a GitHub.
- **Herramientas:** `scripts/generar_hoja_2_paginas.py`, `gdrive`, `gdocs`, `git`.
- **Input:** JSON aprobado del Agente 3 + IDs de carpeta Drive y Google Doc del cliente.
- **Definition of Done (Entregable):** PDF validado de 2 páginas exactas + link clickable en Drive + Google Doc actualizado + backup en GitHub.
- **Estándar de Calidad:** `EXACT PAGE COUNT == 2` obligatorio; checklist arriba de todo en Hoja 1; link verificado.
- **LO QUE NUNCA HACE:** Nunca entrega un PDF de 3+ páginas (si se pasa, devuelve el JSON al Agente 3 para acortar — máx. 2 reintentos); nunca sube `.env` ni claves a GitHub.

---

## 3. Cómo Replicar Este Equipo para 3 a 5 Clientes Locales (En 10 Minutos)

Cuando sumes un nuevo negocio (ej. **Chiche**, una **pinturería**, un **taller** o una **dietética**):
1. Creás una carpeta nueva o repo con 3 archivos cortos en `cerebro/` (identidad/dirección/WA, productos clave, estilo del encargado).
2. Copiás `scripts/cazar_virales.py`, `scripts/generar_hoja_2_paginas.py` y `MEMORY.md`.
3. Cambiás solo el parámetro `--tema` (`indunor`, `chiche`, etc.) y los hashtags del rubro en Apify.
4. En **15 minutos por cliente por semana** les entregás su PDF de 2 hojas respaldado por virales reales `+500K` y cobrás un abono mensual recurrente.
