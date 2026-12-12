# Entrega final - Cloud Provider Analytics

**Jose Emiliano Villaverde** · Minería de Datos II - ISTEA

Esta versión amplía E2 con revenue, soporte, tokens GenAI, cinco consultas en
Astra y comparación de anomalías P99/IQR. Mantengo el procesamiento en un notebook.
Estado técnico: ejecución completa en Colab y Astra verificada el 12/12/2026.
La entrega incluye documentación y defensa por llamada con el profesor.

## Ejecución desde cero en Colab

1. Abrir `Entrega_Final_Jose_Villaverde.ipynb` en Google Colab. Elegir entorno
   **2026.07, Python 3.12, CPU**. Se instalan PySpark 3.5.3 y cassandra-driver 3.29.2.
2. Ejecutar en orden. Al solicitar configuración, subir sólo `config.json` de esta
   carpeta. Al solicitar el dataset, subir el ZIP original del profesor.
3. La configuración usa `/content/md2_final_jose`, separado de la ejecución de E2.
   Revisar las salidas y las muestras de cada paso. No se borra Landing ni el checkpoint.
4. Se generan los seis marts Gold, se repiten las escrituras y se ejecutan seis
   pruebas automáticas. El resumen debe indicar cero errores y cero fallos.
5. En la interfaz de Astra crear un keyspace nuevo `cloud_analytics_final`, dentro
   de una base propia activa. El nombre debe coincidir con `config.json`.
   Descargar el Secure Connect Bundle de esa base y generar un token con permisos
   para crear tablas, escribir, borrar las particiones del ranking y consultar.
6. Continuar el notebook: subir el bundle ZIP e ingresar el token en el campo oculto.
   Se crean cinco tablas, se cargan, se repite la carga y se ejecutan cinco consultas.
7. Revisar que cada consulta devuelva datos. Se eligen organizaciones con datos
   para cada dominio; las fechas se calculan sobre el histórico de la fuente.
8. Descargar `Resultados_Final_MD2_Jose.zip` y el notebook ejecutado mediante
   **Archivo > Descargar > Descargar .ipynb**. Ambos deben formar parte de la entrega.
9. `evidencia/consultas_ejecutadas.cql` contiene los parámetros reales para repetir
   las cinco consultas en CQL console. Los resultados están en `cinco_consultas.json`
   y en las salidas del notebook, como evidencia reproducible.

El profesor debe usar su propia base, bundle y token para reproducir serving.
El procesamiento hasta Gold y las pruebas no necesitan Astra. No publicar accesos.

## Resultados de la ejecución en Colab y Astra

Con el dataset completo: 43.200 eventos Bronze, 40.956 Silver y 2.244 en
Quarantine. Los marts tienen 11.050 filas de costos, 227 de revenue, 984 de soporte,
848 de GenAI, 11.050 de anomalías y 262 de ranking. Las seis pruebas automáticas
pasaron y los conteos se conservaron al repetir. P99 marcó 111 filas e IQR 466.
Los resultados reales están en `evidencia` y en el ZIP incluido. Las cinco consultas
devuelven 33, 3, 2, 3 y 28 filas respectivamente. La recarga mantiene 11.050 filas
diarias, 262 de ranking, 227 de revenue, 984 de soporte y 848 de GenAI.
`evidencia_local` conserva por separado la validación previa del procesamiento.

## Configuración y reinicio

`config.json` externaliza carpeta, keyspace, watermark, percentil, factor IQR y
escala supuesta CSAT. No contiene secretos. Para reanudar se conserva Bronze junto
con su checkpoint. Repetir un dataset idéntico debe mantener los conteos.

Para una prueba totalmente nueva cambiar `base` y usar otro keyspace. Si cambia
la fuente y elimina claves anteriores, también iniciar un keyspace nuevo: los
upserts no eliminan filas ausentes. Conservar las evidencias antes de limpiar
manualmente la carpeta anterior. No eliminar un checkpoint conservando su Bronze.
El ranking elimina y reconstruye sus particiones del corte actual para evitar
que un cambio de costo conserve una segunda fila. La operación no es atómica;
si se interrumpe, volver a ejecutar la carga antes de consultar.

## Pruebas y errores

El notebook ejecuta `unittest` y guarda `evidencia/pruebas.txt`. El mismo código
está en `test_pipeline.py`. Para ejecutarlo fuera de Colab, instalar las mismas
versiones, disponer de Java y ejecutar `python entrega_final/test_pipeline.py`
con la variable de entorno `MD2_BASE` apuntando a la carpeta de resultados.

Las pruebas revisan balances, calidad, variables, claves, suma de costos, revenue
contra el CSV original, tickets/SLA y tokens. La prueba controlada de tardíos y
las repeticiones de streaming/Gold se ejecutan aparte y quedan registradas.
La sección Astra comprueba conteos por tabla antes y después, y exige resultados
no vacíos en las cinco consultas. Para reproducir esa sección se requieren credenciales propias.

Si Python no coincide, elegir el entorno indicado. Si pip informa conflicto con
dataproc-spark-connect, comprobar que la sesión local muestre Spark 3.5.3.
AuthenticationFailed: revisar token, permisos y bundle de la misma base. Un error
de keyspace requiere crearlo en Astra o corregir config.json. Si se cerró la sesión
al finalizar las consultas, reconectar antes de volver a consultar.
Los errores interrumpen la ejecución; no se ocultan pruebas fallidas ni se inventan
resultados de Astra. Conservar las salidas y el log para diagnosticar el paso.

## Archivos

- Notebook: pipeline completo y pruebas visibles, paso a paso.
- `config.json`: parámetros sin secretos.
- `test_pipeline.py`: pruebas automáticas también ejecutables como archivo.
- `consultas.cql`: definiciones y cinco consultas con ejemplos del dataset. Para
  otra fuente usar los parámetros que guarda la ejecución en la evidencia.
- `Datos_y_gobierno.md`: diccionario, reglas, linaje, responsables y limitaciones.
- `Arquitectura.pdf`: diagrama de esta versión.
- `../DECISIONS.md`: decisiones consolidadas y respuesta al feedback.
- `Resultados_Final_MD2_Jose.zip`: capas Parquet, checkpoints y evidencia real.
- `evidencia`: resultados de las cinco consultas, log de tests y conteos.
- `Guion_defensa.md`: explicación y recorrido para la llamada.

## Correspondencia con la evaluación final

| Requisito | Dónde comprobarlo |
|---|---|
| 29. Pipeline completo | Notebook, pasos 1–35; ZIP con capas y resultados |
| 30. Arquitectura consistente | Arquitectura.pdf y DECISIONS.md |
| 31. Batch y streaming | Notebook, pasos 7–12, 25 y 27 |
| 32. Persistencia y serving | Pasos 30–34; consultas.cql y evidencia/cinco_consultas.json |
| 33. Analítica integrada | Paso 22; evidencia/comparacion_anomalias.json |
| 34. Calidad, gobierno y linaje | Pasos 13–17; Datos_y_gobierno.md |
| 35. Configuración y manejo de errores | config.json y secciones anteriores de este README |
| 36. Pruebas y evidencias | Pasos 25–29 y 33; test_pipeline.py y evidencia/pruebas.txt |
| 37. Documentación y presentación ejecutiva | Este README, decisiones, diccionario, arquitectura y diapositivas de apoyo |
| 38. Defensa remota | Guion_defensa.md y demostración de las cinco consultas |

## Preparación de la defensa por llamada

La analítica es exploratoria y retrospectiva. No hay etiquetas reales para medir
precisión; comparar métodos no demuestra que los costos marcados sean errores.
El costo GenAI usa costos incrementales de eventos con tokens informados, sin
inventar una tarifa comercial. Las reglas de factura y CSAT son supuestos explícitos.

La defensa se realiza por llamada con el profesor. La presentación sirve como
apoyo para compartir pantalla. `Guion_defensa.md` propone un recorrido de 8–10
minutos y preguntas de repaso. El notebook ejecutado y las cinco consultas permiten
mostrar la solución sin depender de repetir toda la instalación durante la llamada.
El dataset original comprimido es pequeño (aprox. 2 MB) y permite reproducir el flujo
completo si se solicita. Los accesos de Astra siempre se ingresan de forma privada.

El trabajo se preparó con apoyo de ChatGPT para consultas técnicas y revisión.
Jose debe ejecutar, revisar y poder explicar las decisiones y sus resultados.
