# -*- coding: utf-8 -*-
"""CSV export tests with a synthetic reading (made-up values, no plant data)."""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import lector_modbus as lm  # noqa: E402


def _valores(omitir=()):
    return {addr: (float(i), float(-i)) for i, (addr, _n) in enumerate(lm.REGISTROS_ORDENADOS)
            if addr not in omitir}


def test_encabezado_una_columna_por_variable():
    enc = lm.encabezado_csv()
    assert enc[0] == "timestamp"
    assert len(enc) == len(lm.REGISTROS_ORDENADOS) + 1


def test_fila_usa_abcd_y_deja_vacio_lo_faltante():
    primero = lm.REGISTROS_ORDENADOS[0][0]
    fila = lm.construir_fila_csv("2026-01-01 00:00:00", _valores(omitir={primero}))
    assert fila[0] == "2026-01-01 00:00:00"
    assert fila[1] == ""            # missing variable -> empty cell
    assert fila[2] == 1.0           # ABCD value of the second variable
    assert len(fila) == len(lm.encabezado_csv())


def test_archivo_diario_un_encabezado_y_filas_acumuladas(tmp_path):
    ruta = str(tmp_path / "lecturas_20260101.csv")
    lm.agregar_fila_csv(ruta, "2026-01-01 00:00:00", _valores())
    lm.agregar_fila_csv(ruta, "2026-01-01 00:00:03", _valores())
    with open(ruta, encoding="utf-8", newline="") as f:
        filas = list(csv.reader(f))
    assert len(filas) == 3
    assert filas[0] == lm.encabezado_csv()
    assert filas[1][0] == "2026-01-01 00:00:00" and filas[2][0] == "2026-01-01 00:00:03"
