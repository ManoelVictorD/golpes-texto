"""Testes de schema: o contrato do dataset é fail-closed."""

import csv
from pathlib import Path

import pytest

from golpes_texto.schema import (
    CAMPOS,
    DadoInvalidoError,
    validar_dataset,
    validar_linha,
)

RAIZ = Path(__file__).resolve().parents[1]


def linha_valida(**sobrescrita):
    base = {
        "id": "GT-001",
        "tipo_golpe": "correios-entrega",
        "canal": "sms",
        "data": "2026-12-03",
        "texto": "Sua encomenda está retida. Pague a taxa no link.",
        "sinais": "urgencia|pede-pagamento|link-suspeito",
        "dominio": "rastreio-exemplo.site",
        "fonte": "eset-correios-2026-12",
    }
    base.update(sobrescrita)
    return base


def test_linha_valida_passa():
    saida = validar_linha(linha_valida())
    assert saida["sinais"] == ["urgencia", "pede-pagamento", "link-suspeito"]
    assert saida["id"] == "GT-001"


@pytest.mark.parametrize(
    "campo,valor",
    [
        ("tipo_golpe", "golpe-novo"),
        ("canal", "telegram"),
        ("fonte", "boato"),
        ("data", "2025-12-03"),
        ("data", "2026-13-01"),
        ("data", "03/12/2026"),
        ("id", "GT-1"),
        ("id", "XX-001"),
        ("sinais", "urgencia|urgencia"),
        ("sinais", "sinal-inventado"),
        ("sinais", ""),
        ("dominio", "correios.com.br"),
        ("dominio", "https://exemplo.site"),
        ("texto", "curto demais"),
    ],
)
def test_linha_invalida_rejeitada(campo, valor):
    with pytest.raises(DadoInvalidoError):
        validar_linha(linha_valida(**{campo: valor}))


def test_campo_extra_rejeitado():
    linha = linha_valida()
    linha["campo_novo"] = "x"
    with pytest.raises(DadoInvalidoError):
        validar_linha(linha)


def test_campo_ausente_rejeitado():
    linha = linha_valida()
    del linha["canal"]
    with pytest.raises(DadoInvalidoError):
        validar_linha(linha)


def test_link_suspeito_exige_dominio():
    with pytest.raises(DadoInvalidoError):
        validar_linha(linha_valida(dominio=""))


def test_ids_duplicados_rejeitados():
    with pytest.raises(DadoInvalidoError):
        validar_dataset([linha_valida(), linha_valida()])


def test_dataset_bruto_tem_120_linhas_validas():
    with open(RAIZ / "data" / "raw" / "mensagens_golpe.csv", newline="", encoding="utf-8") as fh:
        leitor = csv.DictReader(fh)
        assert leitor.fieldnames == list(CAMPOS)
        brutas = list(leitor)
    assert len(brutas) == 120
    validadas = validar_dataset(brutas)
    assert len(validadas) == 120
    # 10 tipos x 12 mensagens, 3 canais, 12 meses.
    from collections import Counter

    assert len({linha["tipo_golpe"] for linha in validadas}) == 10
    assert set(Counter(linha["tipo_golpe"] for linha in validadas).values()) == {12}
    assert set(linha["canal"] for linha in validadas) == {"sms", "whatsapp", "email"}
    assert len({linha["data"][:7] for linha in validadas}) == 12


# --- Auditoria 12/12 (frente 3, grupo B): regressões de schema ---


@pytest.mark.parametrize(
    "campo,valor",
    [
        ("data", "2026-02-31"),  # fevereiro não tem 31
        ("data", "2026-04-31"),  # abril não tem 31
        ("data", "2026-02-29"),  # 2026 não é bissexto
        ("id", "GT-+01"),
        ("id", "GT- 01"),
        ("dominio", "Correios.com.br"),
        ("dominio", "correios.com.br."),
        ("dominio", "login.correios.com.br"),
        ("dominio", "correios\t.com.br"),
        ("dominio", "x@correios.com.br"),
        ("dominio", "correios.com.br:443"),
        ("dominio", "c\u043errios.com.br"),  # homoglifo cirílico
        ("dominio", ".."),
    ],
)
def test_schema_rejeita_ofuscacoes(campo, valor):
    with pytest.raises(DadoInvalidoError):
        validar_linha(linha_valida(**{campo: valor}))


def test_texto_com_url_marca_sem_dominio_declarado_rejeitado():
    with pytest.raises(DadoInvalidoError):
        validar_linha(
            linha_valida(
                texto="acesse correios.com.br e pague a taxa agora mesmo",
                sinais="urgencia",
                dominio="",
            )
        )


# --- Auditoria 14/12 (bloco B): domínio texto=declarado e ficcional ---
def test_dominio_do_texto_diverge_do_declarado_rejeitado():
    with pytest.raises(DadoInvalidoError):
        validar_linha(linha_valida(texto="Acesse outro-dominio.site e pague a taxa agora mesmo"))


def test_dominio_sem_marcador_ficcional_rejeitado():
    for dominio in ("loja123.com.br", "outro-dominio.site", "banco-seguro.com"):
        with pytest.raises(DadoInvalidoError):
            validar_linha(linha_valida(dominio=dominio))
    # Padrões ficcionais aceitos: slug descritivo + TLD suspeito/reservado.
    assert validar_linha(linha_valida(dominio="rastreio-correios-pagamento.site"))
    assert validar_linha(linha_valida(dominio="qualquer.example"))
