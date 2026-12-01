# Recuperación automática de fuentes y SEO de mercadillos navideños

## Política de cobertura (diciembre de 2026)

- No perder eventos porque cambie la estructura de una fuente. Mantener el extractor determinista como vía principal y conservar el catálogo anterior cuando falle.
- En la sincronización diaria, `scripts/ai_source_recovery.py` evalúa errores y caídas bruscas de cobertura en fuentes oficiales conocidas. Reutiliza la API de OpenAI existente, sin claves nuevas, con un máximo adicional de tres llamadas y 0,05 USD de coste estimado por ejecución. Las respuestas se guardan por huella del contenido para no repetir gastos.
- Solo recuperar de HTML, JSON de WordPress o texto de PDF de la fuente oficial permitida. No sortear robots.txt, autenticación ni bloqueos de acceso; reportarlos. Los documentos visuales sin texto necesitan la doble verificación visual configurada para los programas municipales que ya la soportan, o revisión.
- La IA diagnostica y propone, pero las reglas locales deciden: exigir evidencia literal de título, fecha completa, hora, recinto y municipio, descartar fechas ambiguas, cancelaciones y datos no acreditados. No inventar precios, gratuidad, imágenes ni coordenadas. No sustituir campos válidos, reactivar cancelados ni duplicar tarjetas.
- Conservar los errores originales y publicar el informe de recuperación en `data/ai_source_recovery_gc.json`; consultar su estado para priorizar nuevas adaptaciones de extractores. Ampliar el registro al incorporar nuevos conectores oficiales.
- Las aportaciones manuales de carteles siguen siendo una fuente importante; contrastarlas con el calendario antes de publicar y evitar duplicidades.

## Mercadillos navideños

Ruta permanente: https://dparranda.es/mercadillos-navidenos-gran-canaria. Se alimenta del catálogo de eventos, incluye mercadillos activos y próximos, agrupa las jornadas por mercado y recinto y enlaza las fichas y sus fuentes. La temporada se calcula dinámicamente. Se indexa y aparece en el sitemap únicamente si hay cobertura suficiente; no crear páginas duplicadas de cada temporada.
