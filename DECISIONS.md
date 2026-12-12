# Decisiones del proyecto - versión final

**Jose Emiliano Villaverde** · Minería de Datos II - ISTEA

Este documento consolida las decisiones que antes estaban repartidas entre E1 y
el README de E2. La carpeta `entrega 2` y su historia Git conservan esa versión.
La implementación ampliada está en `entrega_final`.

## Respuesta a la devolución de E2

| Observación del profesor | Cambio | Evidencia |
|---|---|---|
| Consolidar formalmente la evolución | Actualizar este DECISIONS y el acceso desde README | Este documento y README principal |
| Trasladar verificaciones a tests | Seis pruebas unittest sobre Parquet reales | test_pipeline.py y evidencia/pruebas.txt |
| Comparar P99 con otra alternativa | P99 frente a Q3 + 1.5 × IQR | cost_anomaly_mart y comparacion_anomalias.json |
| Ampliar gobierno | Diccionario, responsables, controles, linaje, retención y límites | Datos_y_gobierno.md |
| Conservar los puntos fuertes | Misma ingesta, prueba separada de tardíos y tablas query-first | Notebook final y comparación con E2 |

## Decisiones consolidadas

1. **Patrón híbrido.** CSV por batch y JSONL por Structured Streaming. Silver y
   Gold se reconstruyen por lotes después de la ingesta availableNow. No afirmo
   que sea un servicio continuo ni incorporo Kafka a este alcance.
2. **Originales y versiones.** Landing queda intacto. Bronze tipa y agrega origen
   e ingestión. Silver controla calidad y conserva v1/v2. Gold tiene grano explícito.
   Tokens/carbono faltantes en v1 permanecen desconocidos, no se imputan como cero.
3. **Particiones.** Parquet diario para eventos y marts diarios; mensual para
   facturación; fecha de ingesta para maestros. Las tablas pequeñas pueden no
   particionarse. No uso org_id como partición de directorio para evitar más archivos.
4. **Tiempo y deduplicación.** UTC, watermark de 90 días para cargar el histórico
   de unos 60 días, deduplicación por event_id y checkpoint. Una prueba aparte de
   10 minutos demuestra tardíos y duplicados. No prometo deduplicación ilimitada
   fuera del horizonte; un backfill debe planificarse desde Landing.
5. **Calidad.** Reglas visibles y Quarantine por fuente. En E2 se comprobaron
   43.200 = 40.956 + 2.244 y 211 costos inválidos. Se preservan esos resultados con
   los mismos datos. Subtotales negativos de factura se aíslan ante la falta de
   tipo de documento. CSAT fuera de la escala supuesta se excluye sólo de la media.
6. **Facturación.** Revenue = (subtotal − créditos + impuestos) × FX. Crédito
   vacío equivale a cero. Se aplica la tasa provista incluso para USD y se explicita
   la inconsistencia potencial. No se inventan tasas ni se mezclan monedas originales.
7. **Soporte.** Agrupo por org/día/severidad. La tasa SLA usa los tickets del mismo
   grupo y el booleano provisto; no deduzco incumplimientos a partir de duración.
   Para la consulta crítica, numerador y denominador son críticos. CSAT supone 1–5
   y queda configurable hasta confirmar el contrato de la fuente.
8. **GenAI.** Agrego sólo eventos GenAI con tokens informados. El costo estimado
   suma sus incrementos observados; no es tarifa por token, factura ni extrapolación
   del histórico sin información.
9. **Anomalías.** Mantengo P99 y comparo IQR global en la misma población. La
   ejecución final confirmó umbral P99 61.2773 (111 filas) e IQR 40.53965 (466 filas).
   Las 111 de P99 están dentro de las 466 de IQR: el segundo método genera más
   candidatos. No equivale a mayor precisión: faltan etiquetas y validación de negocio.
   Ambos umbrales usan el histórico completo, por lo que no se presentan como
   predicción ni evaluación temporal sin información futura. No agrego un modelo
   complejo sólo para usar ML; entrego analítica justificada con sus limitaciones.
10. **Serving query-first.** Cada una de las cinco consultas tiene una tabla y una
    partición adecuada. El ranking ordena costo DESC y se materializa en Spark;
    no se calcula leyendo toda la tabla diaria. Soporte particiona por org/severidad.
    El keyspace final es separado del de E2, configurable y sin secretos en Git.
11. **Idempotencia.** Checkpoint para eventos, overwrite para Gold y claves/upserts
    para serving. El ranking borra y reconstruye las particiones del corte actual
    antes de insertar, porque el costo forma parte de su clave de orden. No es
    una reconstrucción atómica; repetir si se interrumpe. Si cambian/eliminan claves
    de otras fuentes, usar un keyspace limpio para evitar filas antiguas ausentes.
12. **Escala y operación.** Dataset académico pequeño: collect y count(*) se usan
    para carga y comprobación. En producción requerirían otra estrategia. No hay
    dashboard, orquestador ni SLA operativo. Los logs, pruebas y salidas permiten
    diagnosticar una demo remota; no se ocultan errores de conectividad.

## Estado y cierre

El 12/12/2026 Jose ejecutó en Colab el notebook completo con el dataset del curso.
Las seis pruebas pasaron sin fallos. Las cinco consultas de Astra devolvieron datos
y la recarga conservó los conteos en todas las tablas. Los resultados de consulta
coinciden con los Parquet Gold entregados. La evidencia local previa queda separada.

- **Obligatorio para presentar:** publicar la versión final y la documentación,
  comprobar acceso al repositorio y preparar la defensa por llamada. El notebook
  ejecutado, las cinco consultas y sus resultados ya están conservados.
- **Deseable:** calibrar umbrales por servicio/organización con revisión humana y,
  posteriormente, una evaluación temporal que use sólo historia anterior.
- **Fuera de alcance:** Kafka, Docker, dashboard, operación 24/7 y entrenamiento
  supervisado sin etiquetas.

Se declara el apoyo de ChatGPT para consultas técnicas y revisión. La ejecución,
comprensión de las decisiones y defensa son responsabilidad del estudiante.
