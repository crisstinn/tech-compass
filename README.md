# ¿Dónde invertir en tecnología en Europa?

App interactiva que ordena los 27 países de la UE según lo atractivos que son para una empresa
tecnológica. El usuario decide qué le importa más (talento, innovación, costes o entorno) y el
ranking se recalcula al momento.

**App desplegada:** https://tech-compass-cog9.onrender.com

## El problema

Cuando una empresa tecnológica decide dónde abrir una oficina, un centro de I+D o un data center en
Europa, tiene que comparar muchos factores a la vez: si hay talento para contratar, cuánto cuesta
operar, cómo de digitalizado está el país o si es un entorno estable para invertir.

Hoy esa información está **dispersa** en distintas fuentes oficiales (Eurostat, Banco Mundial…) y en
unidades diferentes (porcentajes, euros por hora, índices…), lo que hace difícil compararla. Los
rankings que ya existen dan **una única clasificación igual para todos**, aunque a una startup que
busca programadores no le importa lo mismo que a una empresa que quiere reducir costes.

**Tech Compass** reúne esos datos en un solo sitio y deja que cada empresa decida qué es importante
para ella: el ranking se adapta a sus prioridades y explica por qué cada país queda donde queda.

## Objetivos

- Ayudar a una empresa tecnológica a comparar países europeos para invertir o abrir una sede.
- Que el usuario decida qué le importa más (talento, innovación, costes o entorno) y vea el ranking al momento.
- Usar datos oficiales y públicos, descargados automáticamente.

## Plan de trabajo

- [x] Elegir los indicadores y las fuentes de datos
- [x] Descarga automática desde Eurostat y Banco Mundial
- [x] Cálculo del índice con pesos ajustables
- [x] App interactiva con ranking, mapa y perfil por país
- [x] Despliegue en Render
- [x] Mejoras de diseño: mapa interactivo, podio, perfiles de empresa
- [x] Clustering de países y API REST
- [x] Modelo de predicción de la evolución de cada país

## Funcionalidades

- **Pesos ajustables** por pilar (talento, innovación, costes y entorno) y **perfiles de empresa**
  predefinidos (startup, expansión, I+D, reducir costes, buscar talento), con botón para restablecer.
- **Elección de indicadores** dentro de cada pilar.
- **Ranking** con flechas ▲▼ que indican cuántos puestos sube o baja cada país respecto a pesos iguales.
- **Podio** con los tres mejores países y por qué se recomiendan (en qué destacan y en qué flojean).
- **Mapa interactivo**: nota global, cada pilar o **grupos de países similares** (clustering K-Means).
- **Comparación con la media de la UE** del país elegido (verde = mejor, rojo = peor).
- **Predicción** de cómo evolucionará cada indicador del país elegido en los próximos 2 años (regresión lineal).
- **Descarga** de los resultados en CSV con las preferencias elegidas.
- **API REST** con los resultados en JSON.

## Cómo funciona

1. **Datos** (`src/datos.py`): descarga 8 indicadores de Eurostat y del Banco Mundial
   (lista en `datos/indicadores.csv`) y guarda el dato más reciente de cada país en `datos/datos.csv`
   y todos los años desde 2015 en `datos/historico.csv`.
2. **Índice** (`src/indice.py`): pasa cada indicador a una nota de 0 a 100 (en los costes, más barato = mejor),
   hace la media de cada pilar y la media ponderada de los pilares con los pesos del usuario.
3. **Modelo** (`src/modelo.py`): K-Means (scikit-learn) agrupa los países con un perfil parecido.
4. **Predicción** (`src/prediccion.py`): regresión lineal (scikit-learn) entrenada con la serie de cada país
   e indicador (X = año, y = valor). Prolonga la tendencia 2 años e indica su fiabilidad con el R²
   (va de 0 a 1 y mide cuánto se ajusta la recta a los datos: cuanto más cerca de 1, más fiable).
5. **Perfiles** (`src/perfiles.py`): pesos predefinidos para cada tipo de empresa.
6. **Gráficos** (`src/graficos.py`): ranking, mapa, podio, comparación y predicción (Plotly).
   La explicación "¿Cómo se calcula la nota?" está en `src/explicacion.py` y usa ejemplos con los datos reales.
7. **API REST** (`src/api.py`, Flask-RESTful):
   - `GET /api/ranking` → ranking con pesos iguales
   - `GET /api/ranking/<perfil>` → ranking de un perfil (`startup`, `expansion`, `id`, `costes`, `talento`)
   - `GET /api/pais/<codigo>` → ficha de un país (por ejemplo `/api/pais/ESP`)
   - `GET /api/prediccion/<codigo>/<indicador>` → predicción (por ejemplo `/api/prediccion/ESP/especialistas_tic`)
8. **App** (`app.py`): diseño de la página y callbacks de Dash.

## Limitaciones de los datos

No son errores, sino aspectos a tener en cuenta al interpretar los resultados. Algunos se recogen en
los próximos pasos.

- El ranking, el mapa, el podio y la comparación usan el **dato más reciente** de cada indicador, así que
  no todos son del mismo año (2024–2026). Solo la predicción usa todos los años desde 2015.
  El precio de la luz de 2026 corresponde solo al primer semestre.
- Los datos **no se actualizan solos**: se descargaron de las fuentes con `src/datos.py`. Cuando
  Eurostat o el Banco Mundial publiquen datos nuevos, basta con volver a ejecutar ese script.
- El **PIB per cápita** de Luxemburgo e Irlanda está inflado por la presencia de multinacionales,
  lo que les favorece en el pilar Entorno.
- La normalización **min-max** es sensible a los valores extremos: un país muy alejado del resto
  comprime las notas de los demás.
- Son 8 indicadores: es una aproximación, no un análisis exhaustivo de cada país.
- La **predicción** prolonga la tendencia de los últimos años: es una orientación, no una certeza.
  No puede prever cambios bruscos (crisis, nuevas leyes…) y en indicadores que suben y bajan mucho,
  como el precio de la luz, es poco fiable (R² bajo).

## Próximos pasos

- Añadir más indicadores (fiscalidad, capital riesgo, conectividad 5G…) y ampliar a otros países de Europa
- Probar modelos de predicción más avanzados que la regresión lineal (por ejemplo, series temporales)
- Actualizar los datos automáticamente cada cierto tiempo
- Comparar varios países a la vez
- **Versión para personas**: el mismo enfoque para quien busca a qué país irse a trabajar o vivir
  (salarios, coste de vida, vivienda, calidad de vida…)

## Ejecutar en local

Para usar la app basta con el enlace de arriba. Esto es solo para quien quiera ejecutar o modificar
el código en su ordenador:

```
pip install -r requirements.txt     # instala las librerías necesarias
python app.py                       # arranca la app en http://127.0.0.1:8050
python src/datos.py                 # (opcional) vuelve a descargar los datos actualizados
```

### Tests

Los tests son pequeños programas que comprueban automáticamente que el cálculo del índice es correcto:
que las notas van de 0 a 100, que en los costes el país más barato saca la mejor nota, que los pesos
cambian el ranking y que se pueden quitar indicadores. También comprueban que la predicción prolonga bien
una tendencia. Están en `tests/test_indice.py` y `tests/test_prediccion.py` y se ejecutan con:

```
pip install pytest
python -m pytest
```
