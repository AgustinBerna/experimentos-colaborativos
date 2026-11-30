# Ejecutar los experimentos desde consolidado

Esta carpeta reúne resultados, análisis y copias completas del código publicado de
Agustín, Florencia y Micaela. No es necesario inicializar submódulos para usar estas
copias. Cada experimento conserva su entorno, protocolo y autoría: no instalar todos
los requirements en un mismo entorno.

## Dónde está cada cosa

| Experimento | Código e instrucciones |
|---|---|
| Agustín: Exp1, imputaciones, train marzo–agosto | [Código](codigo/agustin/exp_01_imputacion/) · [Protocolo](codigo/agustin/exp_01_imputacion/README.md) · [Ejecución](codigo/agustin/exp_01_imputacion/EJECUCION_PAQUETE.md) |
| Agustín: Exp2, indicadores y sus lags/deltas | [Código](codigo/agustin/exp_02_indicadores_missing/) · [Protocolo](codigo/agustin/exp_02_indicadores_missing/README.md) · [Ejecución](codigo/agustin/exp_02_indicadores_missing/EJECUCION_PAQUETE.md) |
| Agustín: E7, ceros directos | [Código e instrucciones](codigo/agustin/e7_ceros_gcp/README.md) |
| Florencia: FF+cero y controles de mediana | [Código e instrucciones](codigo/flor/README.md) |
| Micaela: FF+indicadores, FF+mediana posterior y FF limitado | [Código e instrucciones originales](codigo/mica/README.md) |

Las instrucciones siguientes usan una terminal Linux y parten de `consolidado/`.
Reemplazar las rutas de datos y trabajo por rutas propias. Usar directorios de
trabajo nuevos y separados por experimento. El dataset bancario no está incluido;
se requiere el archivo original con los meses necesarios para historia y etiquetas.
No se incluyen modelos ni predicciones por cliente.

## Reconstruir solamente el consolidado

No requiere el dataset ni entrenar. Con Python 3.13 y un entorno dedicado:

```bash
python -m pip install -r requirements.txt
python verificar_codigos.py
python reproducir.py --fuentes fuentes --out ../reproduccion_consolidado
python -m unittest discover -s . -p 'test_consolidado.py'
```

Las tablas y figuras se generan en `../reproduccion_consolidado/consolidado/` y el
dashboard en `../reproduccion_consolidado/docs/consolidado.html`. Plotly está incluido
en `codigo/agustin/e7_ceros_gcp/vendor/`. La prueba comprueba los resultados publicados
en esta carpeta; no certifica una nueva corrida de entrenamiento.

## Agustín: Exp1 y Exp2

Elegir una de las dos carpetas, crear/activar su entorno e instalar sus dependencias.
El entorno registrado de las corridas es Python 3.14.4; los requirements históricos
no certifican por sí solos las versiones efectivamente instaladas.

```bash
cd codigo/agustin/exp_01_imputacion
# Para Exp2: cd codigo/agustin/exp_02_indicadores_missing, desde consolidado/
python -m pip install -r requirements.txt
DATA="/ruta/competencia_02_crudo.csv.gz"
WORK="/ruta/nueva/exp1"
for STEP in auditar particionar preparar modelar; do
  python run_pipeline.py --data "$DATA" --work "$WORK" --step "$STEP" || break
done
```

Para Exp2 elegir otra ruta WORK, por ejemplo `/ruta/nueva/exp2`. Exp1 reutiliza la
selección histórica congelada; Exp2 tiene su propia búsqueda E0. El muestreador de
Optuna no fijó semilla explícita: repetir esa búsqueda no garantiza la misma selección.
Consultar el README de cada experimento antes de ejecutar. El dashboard individual
es opcional y requiere R; `--step all` también ejecuta esa etapa.

Para Ridge, el archivo es `03_imputar_multivariada.py`; para miceforest,
`03_imputar_miceforest.py`. Ambos son invocados por la etapa `preparar`.

E7 es un ejecutor adicional que necesita artefactos de trabajo de Exp1 y Exp2;
no basta con los CSV agregados. Sus requisitos están detallados en su README.
Los scripts GCP originales conservan rutas y buckets históricos: configurar rutas
propias antes de utilizarlos. Los comandos de arriba no activan subida a GCS.

## Florencia

Con un entorno separado de Python 3.12 (corrida original: 3.12.14):

```bash
cd codigo/flor
python -m pip install -r requirements.txt
python reproducir.py --data /ruta/competencia_02_crudo.csv.gz
```

Leer primero su README: el control de mediana actual usa mediana posterior a FF;
el código y la evidencia de la corrida original están en `archivo_corrida_original/`.
Una nueva corrida con el control adaptado no reproduce literalmente el control
histórico. Para recalcular la tabla alineada desde los CSV publicados, sin entrenar:

```bash
python analysis/alinear_control_mica.py
```

## Micaela

La extensión utiliza el pipeline de Exp1. Para marzo–agosto, desde `consolidado/`,
preparar una copia de trabajo fuera de las fuentes preservadas:

```bash
cp -R codigo/agustin/exp_01_imputacion /ruta/nueva/codigo_mica
cp codigo/mica/03_imputar_extra.py codigo/mica/run_extra_marzo_agosto.sh /ruta/nueva/codigo_mica/
cd /ruta/nueva/codigo_mica
python -m pip install -r requirements.txt
PY="$(command -v python)" bash run_extra_marzo_agosto.sh \
  /ruta/competencia_02_crudo.csv.gz /ruta/nueva/resultados_mica "E9 E10 E12"
```

`PY` selecciona explícitamente el Python del entorno activo, en lugar de la ruta
histórica predeterminada del script. Los ZIP originales de marzo–junio y marzo–agosto
están incluidos en `codigo/mica/`. El histórico marzo–junio conserva scripts y CSV,
pero carece de una identidad completa de corrida: no se promete reproducción exacta.
El límite de E12 es de dos registros faltantes consecutivos, no necesariamente dos
meses calendario. Para definiciones y contrastes actualizados prevalece el README
del consolidado sobre los resúmenes históricos de las copias.

## Procedencia y verificación

[MANIFIESTO.json](codigo/MANIFIESTO.json) registra repositorio, commit, ruta original
y SHA256 de cada archivo copiado. `python verificar_codigos.py` comprueba su integridad
sin Git ni paquetes externos. Las copias preservan los bytes de los commits fuente;
sus README y comandos históricos pueden contener rutas externas.

No se sincronizan automáticamente con las carpetas originales o los forks. Para
preparar una nueva versión desde un checkout limpio del repositorio completo, usar
`herramientas/copiar_codigos_consolidado.py --ref COMMIT` con los submódulos fijados
inicializados. Revisar y publicar conjuntamente el manifiesto y las copias.
