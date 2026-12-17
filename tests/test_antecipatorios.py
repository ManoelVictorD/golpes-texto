"""Testes antecipatórios (A109, 17/12/2026): metamórfico de
anonimização, golden de métricas e combinatorial de PII."""

from golpes_texto.analyze import calcular_metricas
from golpes_texto.anonymize import anonimizar_texto, contem_pii


def test_metamorfico_anonimizar_e_idempotente():
    texto = "Ligue para 31 99999-8888 ou acesse banco-exemplo.com/pix"
    uma = anonimizar_texto(texto)
    assert anonimizar_texto(uma) == uma


def test_golden_metricas_de_duas_mensagens():
    linhas = [
        {
            "tipo_golpe": "pix",
            "canal": "whatsapp",
            "texto": "pague agora",
            "data": "2026-12-01",
            "fonte": "teste",
            "sinais": ["urgencia"],
            "dominio": None,
        },
        {
            "tipo_golpe": "pix",
            "canal": "sms",
            "texto": "pague ja por favor",
            "data": "2026-12-02",
            "fonte": "teste",
            "sinais": [],
            "dominio": None,
        },
    ]
    metricas = calcular_metricas(linhas)
    assert metricas["total_mensagens"] == 2


def test_combinatorial_pii_detectada_e_texto_limpo_livre():
    for texto in ["cpf 123.456.789-09", "tel 31 98888-7777"]:
        assert contem_pii(texto), texto
    assert contem_pii("mensagem comum sem dado pessoal") == []
