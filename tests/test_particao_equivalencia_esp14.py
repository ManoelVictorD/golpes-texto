"""Partição de equivalência sobre o detector de PII (ESP-14, A183).

Modelo (ISTQB 4.2.1): oito partições sem sobreposição sobre a
mensagem de entrada, incluindo as inválidas de tipo e de texto
limpo. Cobertura declarada: 8 de 8 partições exercidas.
"""

from golpes_texto.anonymize import anonimizar_texto, contem_pii


def test_particao_texto_limpo_sem_pii():
    assert contem_pii("o banco nunca pede senha por mensagem") == []


def test_particao_cpf_formatado():
    assert "cpf" in contem_pii("meu CPF e 123.456.789-09, confere ai")


def test_particao_telefone_com_ddd():
    assert "telefone" in contem_pii("me liga no (11) 98765-4321 depois")


def test_particao_email():
    assert "email" in contem_pii("responda para joao.silva@exemplo.com")


def test_particao_cnpj():
    assert "cnpj" in contem_pii("CNPJ 12.345.678/0001-90 da empresa")


def test_particao_multiplos_pii_na_mesma_mensagem():
    achados = contem_pii("cpf 123.456.789-09 e email a@exemplo.com")
    assert "cpf" in achados
    assert "email" in achados


def test_particao_invalida_tipo_nao_texto():
    assert contem_pii(12345) == ["tipo-invalido"]
    assert contem_pii(None) == ["tipo-invalido"]


def test_particao_anonimizado_sai_limpo():
    sujo = "meu CPF e 123.456.789-09, liga no (11) 98765-4321"
    assert contem_pii(anonimizar_texto(sujo)) == []
