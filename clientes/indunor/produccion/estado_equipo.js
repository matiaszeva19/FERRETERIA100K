// Estado en tiempo real del Equipo Indunor Ferretería — leído por oficina3d/index.html
window.ESTADO_EQUIPO = {
  negocio: "Indunor Ferretería (@indunorferreteria) — Campana",
  actualizado: "2026-11-30",
  foco: "Semana 2 — Alto Volumen (3 a 6 videos/día de 18–24s): 6 videos nuevos Cero Memoria + Banco de Remixes + Hoja Fácil de Rodaje PDF (2 páginas)",
  ciclo_actual: "Semana 2 (2026-11-30): 6 videos nuevos 18–24s (Electrodos, Alambre, Siliconas, Bulonería, Cintas, Combo Finde) + Plan 3–6 videos/día + Collab local + PDF 2 hojas",
  agentes: [
    {
      id: "maestro",
      nombre: "Agente Maestro",
      subtitulo: "Orquestador & Quality Gate (Semana 2)",
      estado: "ENTREGADO",
      color: "#38bdf8",
      rol: "Orquestó la corrida Semana 2 de Alto Volumen (3–6 videos/día de 18–24s) aislando 100% los datos de Indunor Ferretería y validando PDF exacto de 2 páginas.",
      analisis_previo: "Corrigió duración (18–24s vs >35s que cayeron a <460 vistas) y blindó el perfil de IG a 1 publicación diaria apoyada por 2–3 Reels Trial y 2–3 TikToks.",
      conexiones: ["cerebro", "analista", "guionista", "carruseles", "editor"],
      entregable_actual: "produccion/Hoja_Facil_Rodaje_Semana_02_Indunor.pdf"
    },
    {
      id: "analista",
      nombre: "Agente 1 & 2: Radar +500K + Auditoría Local",
      subtitulo: "Métricas Semana 1 + Referentes Virales",
      estado: "ENTREGADO",
      color: "#a78bfa",
      rol: "Auditó métricas reales de Semana 1 (Pileta verde 1.488 vistas, Supercombo 393 vistas, caída por doble posteo en Feed a 56 vistas) y cruzó referentes virales (@marito.laurens, @soyoscarmario, @benfromthehardwarestore).",
      analisis_previo: "Definió 6 productos nuevos sin repetir (Electrodos, Alambre, Siliconas, Bulonería, Cintas, Combo Finde) y regla de 4 cambios obligatorios para remixes.",
      conexiones: ["maestro", "guionista", "carruseles", "editor"],
      entregable_actual: "produccion/grillas/semana_02_alto_volumen.md"
    },
    {
      id: "guionista",
      nombre: "Agente 3: Guionista Cero Memoria",
      subtitulo: "6 Videos Nuevos (18–24s · Mostrador)",
      estado: "ENTREGADO",
      color: "#f59e0b",
      rol: "Redactó el JSON cerrado de los 6 videos nuevos de 18–24s en formato Cero Memorización (título CapCut ≤12 palabras, seg 0 visual, 2 preguntas atrás de cámara, 3 datos y cierre a WhatsApp/Guardados).",
      analisis_previo: "Aprobó Filtro Anti-IA, sin ASMR y sin carteles gigantes de precio; listo para grabar los 6 videos en 20 minutos.",
      conexiones: ["analista", "carruseles", "editor", "maestro"],
      entregable_actual: "produccion/guiones/semana_02_hoja_rodaje.json"
    },
    {
      id: "carruseles",
      nombre: "Plan Alto Volumen & Remixes",
      subtitulo: "Grilla 3–6 Videos/Día + IG Collab Local",
      estado: "ENTREGADO",
      color: "#10b981",
      rol: "Armó la hoja de ruta Lunes a Domingo con 1 video diario al Feed, 2–3 Reels Trial espaciados 3–4h, 2–3 TikToks diarios, banco de 8 remixes de Semana 1 y acción de Collab local con herrero/tallerista de Campana.",
      analisis_previo: "Cargado en Google Drive y en pestaña nueva 'Semana 2 — Alto Volumen' del Google Doc vivo del cliente.",
      conexiones: ["analista", "guionista", "editor", "maestro"],
      entregable_actual: "produccion/grillas/semana_02_alto_volumen.md"
    },
    {
      id: "editor",
      nombre: "Agente 4: Constructor PDF 2 Hojas + Drive",
      subtitulo: "PDF 2 Páginas + Docs + GitHub",
      estado: "ENTREGADO",
      color: "#fb7185",
      rol: "Generó Hoja_Facil_Rodaje_Semana_02_Indunor.pdf (verificado EXACT PAGE COUNT == 2), subió entregables a Google Drive, creó pestaña en Google Doc vivo y respaldó cambios en GitHub.",
      analisis_previo: "Checklist arriba de todo en Hoja 1, flujo vertical limpio de 1 columna y link final verificado en Drive.",
      conexiones: ["analista", "guionista", "carruseles", "maestro"],
      entregable_actual: "produccion/Hoja_Facil_Rodaje_Semana_02_Indunor.pdf"
    }
  ],
  flujos: [
    ["cerebro", "maestro"],
    ["maestro", "analista"],
    ["analista", "guionista"],
    ["analista", "carruseles"],
    ["analista", "editor"],
    ["guionista", "carruseles"],
    ["guionista", "editor"],
    ["carruseles", "editor"],
    ["editor", "maestro"]
  ]
};
