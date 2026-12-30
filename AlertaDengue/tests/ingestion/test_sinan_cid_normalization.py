from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import pytest

from ingestion.utils import normalize_cid10, parse_data


@pytest.mark.parametrize(
    ("value", "default", "expected"),
    [
        (None, "A92.0", "A92.0"),
        (np.nan, "A92.0", "A92.0"),
        (pd.NA, "A92.0", "A92.0"),
        ("", "A92.0", "A92.0"),
        ("   ", "A92.0", "A92.0"),
        ("A920", "A90", "A92.0"),
        ("A92.0", "A90", "A92.0"),
        ("A92.8", "A90", "A928"),
        ("A928", "A90", "A928"),
        ("A92", "A90", "A92"),
    ],
)
def test_normalize_cid10(value: object, default: str, expected: str) -> None:
    assert normalize_cid10(value, default) == expected


def _parse_cid_chunk(values: list[Any]) -> pd.Series:
    size = len(values)
    df = pd.DataFrame(
        {
            "ID_AGRAVO": pd.Series(values, dtype=object),
            "NU_NOTIFIC": ["1"] * size,
            "ID_MUNICIP": [3304557] * size,
            "CS_SEXO": ["M"] * size,
            "NU_IDADE_N": [20] * size,
            "ID_DISTRIT": [None] * size,
            "ID_BAIRRO": [None] * size,
            "ID_UNIDADE": [None] * size,
            "RESUL_PCR_": [None] * size,
            "CRITERIO": [None] * size,
            "CLASSI_FIN": [None] * size,
            "SEM_PRI": ["202501"] * size,
            "NU_ANO": [2025] * size,
            "SEM_NOT": ["202501"] * size,
        }
    )
    return parse_data(df, default_cid="A92.0", year=2025)["ID_AGRAVO"]


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ([None, "A90"], ["A92.0", "A90"]),
        (["A90", np.nan], ["A90", "A92.0"]),
        ([pd.NA, "A92.8"], ["A92.0", "A928"]),
        (["A92.8", pd.NA], ["A928", "A92.0"]),
        ([None, np.nan, pd.NA], ["A92.0", "A92.0", "A92.0"]),
    ],
)
def test_parse_data_normalizes_missing_cid_values(
    values: list[Any], expected: list[str]
) -> None:
    assert _parse_cid_chunk(values).tolist() == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("A920", "A92.0"),
        ("A92.0", "A92.0"),
        ("A92.8", "A928"),
        ("A928", "A928"),
        ("A92", "A92"),
    ],
)
def test_parse_data_preserves_explicit_cid_variants(
    value: str, expected: str
) -> None:
    assert _parse_cid_chunk([value]).tolist() == [expected]
