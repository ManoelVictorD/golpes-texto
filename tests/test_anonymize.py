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


def test_cnpj_sem_formatacao_detectado():
    # A21, passada 4: 14 dígitos seguidos também são CNPJ.
    assert "cnpj" in contem_pii("CNPJ 11222333000181 da empresa")


def test_telefone_com_ddi_detectado():
    # A21, passada 4: telefone com DDI (+55) tem 12–13 dígitos.
    assert "telefone" in contem_pii("me chama no 5511999999999")
    assert "telefone" in contem_pii("me chama no +5511999999999")


def test_cpf_com_espacos_detectado():
    # A21, passada 4: CPF com espaços entre os grupos.
    assert "cpf" in contem_pii("meu CPF é 123 456 789 09, pode conferir")
    assert "cpf" in contem_pii("meu CPF é 123.456.789 09, pode conferir")


def test_rg_detectado():
    # A21, passada 4: RG formatado também é PII.
    assert "rg" in contem_pii("meu RG é 12.345.678-9, anota aí")


def test_cartao_detectado():
    # A21, passada 4: cartão de 16 dígitos, com ou sem separadores.
    assert "cartao" in contem_pii("cartão 4111111111111111 vence em breve")
    assert "cartao" in contem_pii("cartão 4111 1111 1111 1111 vence em breve")


def test_nome_com_zero_width_space_detectado():
    # A21, passada 4: ZWSP entre "Olá" e o nome não esconde o nome.
    assert "nome-proprio-suspeito" in contem_pii("Olá\u200bCarlos, tudo bem?")
    assert "nome-proprio-suspeito" in contem_pii("Olá Carlos, tudo bem?")


def test_cpf_fullwidth_detectado():
    # A21, passada 4: dígitos fullwidth são normalizados (NFKC) antes
    # da detecção.
    assert "cpf" in contem_pii("meu CPF é １２３４５６７８９０９, pode conferir")


def test_anonimizar_redige_novos_tipos():
    saida = anonimizar_texto(
        "CNPJ 11222333000181, tel 5511999999999, CPF 123 456 789 09, "
        "RG 12.345.678-9, cartão 4111111111111111")
    assert contem_pii(saida) == []
    assert "[CNPJ]" in saida and "[TELEFONE]" in saida
    assert "[CPF]" in saida and "[RG]" in saida and "[CARTAO]" in saida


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


# --- Auditoria 12/12 (frente 3, grupo B): regressões de ofuscação ---

def test_nome_acentuado_minusculo_e_saudacoes():
    for texto in ("Olá João, sua conta será bloqueada",
                  "Olá José, sua conta será bloqueada",
                  "Olá carlos, sua conta será bloqueada",
                  "Oi Carlos, sua conta será bloqueada",
                  "Prezado(a) Carlos, sua conta será bloqueada"):
        assert "nome-proprio-suspeito" in contem_pii(texto), texto
        assert contem_pii(anonimizar_texto(texto)) == [], texto


def test_nome_com_invisiveis_detectado():
    # LRM, CGJ, variation selector e controle bidirecional entre a
    # saudação e o nome não escondem o nome.
    for invisivel in ("\u200e", "\u034f", "\ufe0f", "\u202e"):
        texto = f"Olá{invisivel}Carlos, sua conta será bloqueada"
        assert "nome-proprio-suspeito" in contem_pii(texto), repr(texto)
        assert contem_pii(anonimizar_texto(texto)) == [], repr(texto)


def test_saudacao_sem_nome_nao_e_pii():
    assert contem_pii("Prezado cliente, sua conta será bloqueada") == []
    assert contem_pii("Olá [NOME], aqui é do [BANCO]") == []


def test_cpf_com_separadores_alternativos_e_invisiveis():
    for texto in ("cpf 123-456-789-09 aqui", "cpf 123/456/789/09 aqui",
                  "cpf 123_456_789_09 aqui", "cpf 1\u200b23.456.789-09 aqui",
                  "cpf 123\u200e456\u200e789\u200e09 aqui"):
        assert "cpf" in contem_pii(texto), texto
        assert contem_pii(anonimizar_texto(texto)) == [], texto


def test_telefone_com_espacos_e_pontos():
    for texto in ("ligue +55 11 99999 9999 agora", "ligue 11.99999.9999 agora",
                  "ligue 11 99999 9999 agora"):
        assert "telefone" in contem_pii(texto), texto
        assert contem_pii(anonimizar_texto(texto)) == [], texto


def test_cartao_amex_e_com_pontos():
    for texto in ("cartao 3782 822463 10005 bloqueado",
                  "cartao 4111.1111.1111.1111 bloqueado"):
        assert "cartao" in contem_pii(texto), texto
        assert contem_pii(anonimizar_texto(texto)) == [], texto


def test_cnpj_alfanumerico_2026():
    for texto in ("empresa 12.ABC.345/01DE-35 cobrou",
                  "empresa 12ABC34501DE35 cobrou"):
        assert "cnpj" in contem_pii(texto), texto
        assert contem_pii(anonimizar_texto(texto)) == [], texto


def test_rg_com_espacos_placa_e_cep():
    assert "rg" in contem_pii("rg 12 345 678 9 bloqueado")
    assert "placa" in contem_pii("veiculo placa ABC1D23 foi multado")
    assert "cep" in contem_pii("endereco cep 01310-100 sao paulo")
    for texto in ("rg 12 345 678 9 bloqueado", "placa ABC1D23 multado",
                  "cep 01310-100 sao paulo"):
        assert contem_pii(anonimizar_texto(texto)) == [], texto


def test_email_arroba_escrito_e_homoglifo():
    for texto in ("escreva para joao.silva [arroba] gmail.com agora",
                  "escreva para joao@gm\u0430il.com agora"):
        assert "email" in contem_pii(texto), texto
        assert contem_pii(anonimizar_texto(texto)) == [], texto


def test_url_marca_em_todas_as_formas():
    for texto in ("acesse https://login.correios.com.br/pague",
                  "acesse https://" + "x@correios.com.br/pague",
                  "acesse correios.com.br/pague agora",
                  "acesse www.correios.com.br/pague agora"):
        assert "url-marca-real" in contem_pii(texto), texto
        assert contem_pii(anonimizar_texto(texto)) == [], texto
    # Domínio ficcionalizado com a marca dentro do rótulo não é URL real.
    assert "url-marca-real" not in contem_pii(
        "acesse rastreio-correios-pagamento.site agora")


def test_anonimizar_remove_nome_e_url_marca():
    saida = anonimizar_texto("Olá Maria, acesse https://correios.com.br/pague")
    assert "Maria" not in saida and "correios.com.br" not in saida
    assert contem_pii(saida) == []


# --- Auditoria 14/12 (bloco B): boleto, agência/conta, nome, nascimento ---
def test_boleto_agencia_nome_nascimento_detectados_e_redigidos():
    casos = {
        "boleto": [
            "Pague o boleto 34191790010104351004791020150008291070026000 hoje",
            "linha digitavel 34191.79001 01043.510047 91020.150008 2 91070000026000",
        ],
        "agencia-conta": ["Agência 1234 conta 56789-0 foi bloqueada"],
        "nome-proprio-suspeito": ["Conta de João Silva foi bloqueada, regularize"],
        "data-nascimento": ["Confirme: Nascimento 12/03/1985 para liberar"],
    }
    for tipo, textos in casos.items():
        for texto in textos:
            assert tipo in contem_pii(texto), texto
            assert contem_pii(anonimizar_texto(texto)) == [], texto


def test_sem_falso_positivo_nos_novos_padroes():
    for texto in (
        "Sua conta foi bloqueada, regularize pelo aplicativo oficial",
        "O boleto vence amanhã, pague pelo aplicativo do banco",
        "Aniversário da loja: 50% de desconto hoje",
    ):
        assert contem_pii(texto) == [], texto
