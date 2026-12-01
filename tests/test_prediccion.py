"""Tests del modelo de predicción. Ejecutar:  python -m pytest"""
import pandas as pd

from src.prediccion import predecir


def _historico(valores, años):
    return pd.DataFrame({"pais": "AAA", "indicador": "x", "año": años, "valor": valores})


def test_prolonga_una_recta_perfecta():
    # Sube 2 cada año: 10, 12, 14, 16, 18 -> en los dos años siguientes, 20 y 22
    h = _historico([10, 12, 14, 16, 18], [2020, 2021, 2022, 2023, 2024])
    r = predecir(h, "AAA", "x")
    assert r["prediccion"]["año"].tolist() == [2025, 2026]
    assert [round(v, 6) for v in r["prediccion"]["valor"]] == [20, 22]
    assert round(r["cambio_anual"], 6) == 2 and round(r["r2"], 6) == 1


def test_sin_datos_suficientes_no_predice():
    h = _historico([10, 12, 14], [2022, 2023, 2024])
    assert predecir(h, "AAA", "x") is None
