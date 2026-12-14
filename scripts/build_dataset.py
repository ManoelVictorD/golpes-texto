#!/usr/bin/env python3
"""Constrói o dataset processado a partir de data/raw/mensagens_golpe.csv.

Passos: lê o CSV bruto -> valida cada linha (schema fail-closed) ->
escreve data/processed/mensagens_golpe.csv (normalizado, ordem estável)
e data/processed/dataset.json (formato consumível pelo checa-golpe).

Uso: python3 scripts/build_dataset.py [--check]
  --check: só valida, sem escrever (usado pelo CI antes do build).
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from golpes_texto.export import celula_csv_segura, escrever_json, exportar_dataset  # noqa: E402
from golpes_texto.schema import validar_dataset  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
BRUTO = RAIZ / "data" / "raw" / "mensagens_golpe.csv"
PROCESSADO_DIR = RAIZ / "data" / "processed"
CSV_PROCESSADO = PROCESSADO_DIR / "mensagens_golpe.csv"
JSON_EXPORT = PROCESSADO_DIR / "dataset.json"

CAMPOS_CSV = ("id", "tipo_golpe", "canal", "data", "texto", "sinais",
              "dominio", "fonte")


def carregar_bruto() -> list:
    with open(BRUTO, newline="", encoding="utf-8") as fh:
        leitor = csv.DictReader(fh)
        if leitor.fieldnames != list(CAMPOS_CSV):
            raise SystemExit(
                f"colunas do CSV bruto fora do schema: {leitor.fieldnames}"
            )
        return list(leitor)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="só valida, sem escrever saídas")
    args = parser.parse_args(argv)

    linhas = validar_dataset(carregar_bruto())
    print(f"validadas {len(linhas)} mensagens (0 PII, 0 fora do schema)")
    if args.check:
        return 0

    PROCESSADO_DIR.mkdir(parents=True, exist_ok=True)
    with open(CSV_PROCESSADO, "w", newline="", encoding="utf-8") as fh:
        escritor = csv.DictWriter(fh, fieldnames=list(CAMPOS_CSV))
        escritor.writeheader()
        for linha in linhas:
            escritor.writerow({
                campo: celula_csv_segura(valor)
                for campo, valor in {**linha, "sinais": "|".join(linha["sinais"])}.items()
            })
    escrever_json(exportar_dataset(linhas), str(JSON_EXPORT))
    print(f"escrito {CSV_PROCESSADO} e {JSON_EXPORT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
