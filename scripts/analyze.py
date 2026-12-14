#!/usr/bin/env python3
"""Recalcula as métricas do dataset e escreve data/processed/metricas.json
+ os CSVs agregados (termos_frequentes.csv, por_tipo.csv, serie_mensal.csv).

Uso: python3 scripts/analyze.py
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from golpes_texto.analyze import calcular_metricas
from golpes_texto.export import celula_csv_segura  # noqa: E402
from golpes_texto.schema import validar_dataset  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
PROCESSADO_DIR = RAIZ / "data" / "processed"
CSV_PROCESSADO = PROCESSADO_DIR / "mensagens_golpe.csv"


def main() -> int:
    with open(CSV_PROCESSADO, newline="", encoding="utf-8") as fh:
        linhas = validar_dataset(list(csv.DictReader(fh)))
    metricas = calcular_metricas(linhas)

    with open(PROCESSADO_DIR / "metricas.json", "w", encoding="utf-8") as fh:
        json.dump(metricas, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    def escrever_csv(nome, campos, registros):
        with open(PROCESSADO_DIR / nome, "w", newline="",
                  encoding="utf-8") as fh:
            escritor = csv.DictWriter(fh, fieldnames=list(campos))
            escritor.writeheader()
            escritor.writerows(
                {campo: celula_csv_segura(valor) for campo, valor in r.items()}
                for r in registros
            )

    escrever_csv("termos_frequentes.csv", ("termo", "ocorrencias", "mensagens"),
                 metricas["termos_frequentes"])
    escrever_csv("por_tipo.csv", ("tipo", "mensagens", "percentual"),
                 metricas["por_tipo"])
    escrever_csv("serie_mensal.csv", ("mes", "mensagens"),
                 metricas["serie_mensal"])
    print(f"métricas calculadas: {metricas['total_mensagens']} mensagens, "
          f"{metricas['tipos_golpe']} tipos, "
          f"{len(metricas['termos_frequentes'])} termos no top 30")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
