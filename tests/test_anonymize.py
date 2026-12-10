"""Testes de anonimização: nenhum PII chega ao dataset."""

import csv
from pathlib import Path

from golpes_texto.anonymize import anonimizar_texto, contem_pii

RAIZ = Path(__file__).resolve().parents[1]


def test_cpf_formatado_detectado():
    assert "cpf" in contem_pii("meu CPF é 123.456.789-09, pode conferir")


def test_cpf_sequencia_detectada():
    assert "cpf" in contem_pii("cpf 12345678909 aqui")


def test_telefone_detectado():
    assert "telefone" in contem_pii("me liga no (11) 98765-4321")


def test_email_detectado():
    assert "email" in contem_pii("responda para joao.silva@exemplo.com")


def test_cnpj_detectado():
    assert "cnpj" in contem_pii("CNPJ 12.345.678/0001-90 da empresa")


def test_url_marca_real_detectada():
    assert "url-marca-real" in contem_pii(
        "acesse https://www.correios.com.br/rastreio")


def test_marcadores_passam_limpos():
    texto = ("Olá [NOME], aqui é do [BANCO]. Confirme o [CPF] e ligue "
             "para [TELEFONE]. Processo do [SERVICO].")
    assert contem_pii(texto) == []


def test_anonimizar_texto_substitui_pii():
    saida = anonimizar_texto(
        "CPF 123.456.789-09, telefone (11) 98765-4321, "
        "email a@b.com, CNPJ 12.345.678/0001-90")
    assert contem_pii(saida) == []
    assert "[CPF]" in saida and "[TELEFONE]" in saida


def test_anonimizar_texto_rejeita_nao_string():
    import pytest
    with pytest.raises(TypeError):
        anonimizar_texto(123)


def test_nenhum_pii_no_dataset_bruto_nem_processado():
    for caminho in (RAIZ / "data" / "raw" / "mensagens_golpe.csv",
                    RAIZ / "data" / "processed" / "mensagens_golpe.csv"):
        with open(caminho, newline="", encoding="utf-8") as fh:
            for i, linha in enumerate(csv.DictReader(fh), 1):
                achados = contem_pii(linha["texto"])
                assert achados == [], f"{caminho} linha {i}: {achados}"
                assert "correios.com.br" not in linha["dominio"]
                assert "gov.br" not in linha["dominio"]
