"""Testes de normalização e de métricas."""

import csv
import json
from pathlib import Path

from golpes_texto.analyze import calcular_metricas
from golpes_texto.normalize import normalizar, tokens
from golpes_texto.schema import validar_dataset

RAIZ = Path(__file__).resolve().parents[1]


def carregar_validadas():
    with open(RAIZ / "data" / "processed" / "mensagens_golpe.csv",
              newline="", encoding="utf-8") as fh:
        return validar_dataset(list(csv.DictReader(fh)))


def test_homoglifo_cirilico_mapeado():
    # "bloqueado" com 'а' cirílico no lugar do 'a'.
    assert normalizar("bloque\u0430do") == "bloqueado"


def test_caractere_invisivel_removido():
    assert normalizar("bloque\u200bado") == "bloqueado"


def test_acento_removido_e_minuscula():
    assert normalizar("ATENÇÃO Urgente") == "atencao urgente"


def test_tokens_descartam_stopwords_numeros_e_marcadores():
    toks = tokens("[NOME], pague R$ 67,90 no link hoje, não perca!")
    assert "nome" not in toks
    assert "67" not in toks and "90" not in toks
    assert "nao" not in toks
    assert "pague" in toks and "link" in toks


def test_metricas_totais():
    linhas = carregar_validadas()
    metricas = calcular_metricas(linhas)
    assert metricas["total_mensagens"] == 120
    assert metricas["tipos_golpe"] == 10
    assert metricas["periodo"] == {"inicio": "2026-01-08",
                                   "fim": "2026-12-10"}
    assert sum(p["mensagens"] for p in metricas["por_tipo"]) == 120
    assert sum(p["mensagens"] for p in metricas["por_canal"]) == 120
    assert sum(p["mensagens"] for p in metricas["serie_mensal"]) == 120


def test_taxas_coerentes():
    linhas = carregar_validadas()
    metricas = calcular_metricas(linhas)
    # Urgência é o sinal dominante; link aparece em mais da metade.
    assert metricas["taxas"]["com_urgencia_percentual"] > 85.0
    assert metricas["taxas"]["com_link_percentual"] > 50.0
    assert metricas["taxas"]["pede_pagamento_percentual"] > 40.0
    # Dezembro concentra os golpes de 13º e Correios.
    dezembro = [p for p in metricas["serie_mensal"] if p["mes"] == "2026-12"][0]
    assert dezembro["mensagens"] == 35


def test_termo_mais_frequente_e_link():
    linhas = carregar_validadas()
    metricas = calcular_metricas(linhas)
    top = metricas["termos_frequentes"][0]
    assert top["termo"] == "link"
    assert top["ocorrencias"] == 72
    assert len(metricas["termos_frequentes"]) == 30
    assert all(isinstance(t["termo"], str) and not t["termo"].isdigit()
               for t in metricas["termos_frequentes"])


def test_termos_por_tipo_distinguem_golpes():
    linhas = carregar_validadas()
    metricas = calcular_metricas(linhas)
    assert metricas["termos_por_tipo"]["correios-entrega"][0]["termo"] in (
        "correios", "taxa")
    assert metricas["termos_por_tipo"]["decimo-terceiro"][0]["termo"] == "13o"


def test_metricas_commitadas_iguais_as_recalculadas():
    linhas = carregar_validadas()
    recalculadas = calcular_metricas(linhas)
    with open(RAIZ / "data" / "processed" / "metricas.json",
              encoding="utf-8") as fh:
        commitadas = json.load(fh)
    assert recalculadas == commitadas


def test_dataset_vazio_rejeitado():
    import pytest
    with pytest.raises(ValueError):
        calcular_metricas([])
