"""Modelo de predicción: ¿cómo evolucionará un indicador en un país?

Se usa una regresión lineal (aprendizaje supervisado, scikit-learn):
    - X (entrada): el año
    - y (lo que se predice): el valor del indicador en ese país
El modelo aprende la tendencia de los años con datos (desde 2015) y la
prolonga a los próximos años. Es una tendencia, no una certeza.
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

MINIMO_AÑOS = 4  # con menos datos la tendencia no es fiable


def predecir(historico, pais, indicador, años_futuros=2):
    """Devuelve un diccionario con la serie real, la predicción y la calidad del ajuste.

    Si no hay datos suficientes, devuelve None.
    """
    serie = historico[(historico["pais"] == pais) & (historico["indicador"] == indicador)]
    serie = serie.sort_values("año")[["año", "valor"]]
    if len(serie) < MINIMO_AÑOS:
        return None

    # 1. Entrenar: el año explica el valor
    X = serie[["año"]].to_numpy()
    y = serie["valor"].to_numpy()
    modelo = LinearRegression().fit(X, y)

    # 2. Predecir los próximos años
    ultimo = int(serie["año"].max())
    años_pred = np.arange(ultimo + 1, ultimo + 1 + años_futuros).reshape(-1, 1)
    prediccion = pd.DataFrame({"año": años_pred.ravel(), "valor": modelo.predict(años_pred)})

    # Recta ajustada en los años con datos (para dibujar la tendencia)
    ajuste = pd.DataFrame({"año": serie["año"], "valor": modelo.predict(X)})

    return {
        "serie": serie,
        "ajuste": ajuste,
        "prediccion": prediccion,
        "cambio_anual": float(modelo.coef_[0]),  # cuánto sube o baja cada año
        "r2": float(modelo.score(X, y)),         # 1 = la recta explica perfectamente los datos
    }
