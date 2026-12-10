"""Anonimização (LGPD art. 12 + baseline B7/A11).

O dataset já nasce anonimizado: as mensagens são reconstruções de
padrões denunciados publicamente, com marcadores no lugar de qualquer
dado identificável. Este módulo é a segunda barreira: detecta PII que
tenha escapado para o dataset (o schema chama contem_pii em cada linha)
e anonimiza texto arbitrário (ex.: contribuição futura) antes de ele
entrar no dataset.

Regra: PII detectado = linha rejeitada, nunca "limpa em silêncio".
anonimizar_texto() existe para o fluxo de contribuição documentado no
DATA-CARD.md — e seus testes provam que nada escapa.
"""

from __future__ import annotations

import re

# Marcadores permitidos no dataset (o único "dado pessoal" que aparece).
MARCADORES_PERMITIDOS = ("[NOME]", "[NOME FICTICIO]", "[CPF]", "[TELEFONE]",
                         "[BANCO]", "[LOJA]", "[EMPRESA]", "[SERVICO]",
                         "[CORRETORA]", "[CHAVE]", "[NUMERO]",
                         "[EMPRESA DE ENERGIA]")

# Domínios reais de marcas — NUNCA podem aparecer no dataset. Os domínios
# do dataset são ficcionalizados (preservam o padrão: TLD suspeito,
# typosquatting) para que o dataset não difame nem replique infraestrutura
# real de golpe.
DOMINIOS_REAIS_PROIBIDOS = frozenset({
    "correios.com.br", "www.correios.com.br", "correios.com",
    "gov.br", "www.gov.br", "receita.fazenda.gov.br",
    "caixa.gov.br", "bb.com.br", "bradesco.com.br", "itau.com.br",
    "santander.com.br", "nubank.com.br", "inter.com.br",
    "mercadolivre.com.br", "amazon.com.br", "shopee.com.br",
    "whatsapp.com", "instagram.com", "facebook.com", "gmail.com",
})

# CPF: 000.000.000-00 ou 11 dígitos seguidos (com checagem de dígitos
# repetidos — 111.111.111-11 também é PII em potencial).
_CPF_FORMATADO = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")
_CPF_SEQUENCIA = re.compile(r"(?<!\d)\d{11}(?!\d)")

# Telefone brasileiro: (00) 90000-0000, 00 90000-0000, 00900000000.
_TELEFONE = re.compile(
    r"(?:\(\d{2}\)\s?|\b\d{2}\s)\d{4,5}-\d{4}\b|\b\d{10,11}\b"
)

# E-mail.
_EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")

# Chave Pix aleatória (UUID) e CNPJ.
_UUID = re.compile(
    r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b",
    re.IGNORECASE,
)
_CNPJ = re.compile(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b")

# URL com domínio real de marca (http(s)://marca...). URLs com domínio
# ficcionalizado são o conteúdo do dataset e passam — o schema veta os
# domínios reais pelo nome, não pela presença de URL.
_URL_MARCA = re.compile(
    r"https?://(?:www\.)?(?:correios|gov|caixa|bb|bradesco|itau|santander|"
    r"nubank|mercadolivre|amazon|shopee|whatsapp|instagram|facebook)"
    r"\.[a-z.]+",
    re.IGNORECASE,
)


def _sem_marcadores(texto: str) -> str:
    """Remove os marcadores permitidos antes da varredura de PII."""
    saida = texto
    for marcador in MARCADORES_PERMITIDOS:
        saida = saida.replace(marcador, " ")
    return saida


def contem_pii(texto: str) -> list:
    """Devolve a lista de tipos de PII encontrados no texto (vazia = limpo).

    Fail-closed: qualquer achado rejeita a linha. O detector é
    conservador de propósito — um falso positivo custa uma revisão
    humana, um falso negativo custa um vazamento.
    """
    if not isinstance(texto, str):
        return ["tipo-invalido"]
    limpo = _sem_marcadores(texto)
    achados = []
    if _CPF_FORMATADO.search(limpo) or _CPF_SEQUENCIA.search(limpo):
        achados.append("cpf")
    if _TELEFONE.search(limpo):
        achados.append("telefone")
    if _EMAIL.search(limpo):
        achados.append("email")
    if _UUID.search(limpo):
        achados.append("chave-pix-uuid")
    if _CNPJ.search(limpo):
        achados.append("cnpj")
    if _URL_MARCA.search(limpo):
        achados.append("url-marca-real")
    # Nome próprio fora de marcador: o dataset usa [NOME]; um nome em
    # texto corrido após "Olá"/"Prezado" é suspeito. Só sinaliza quando
    # o padrão é "Olá X," / "Prezado X," com palavra capitalizada —
    # padrão típico de saudação com nome real.
    if re.search(r"\b(?:Ol[aá]|Prezado|Prezada|Sr\.?|Sra\.?)\s+[A-Z][a-z]{2,}\b", limpo):
        achados.append("nome-proprio-suspeito")
    return achados


def anonimizar_texto(texto: str) -> str:
    """Substitui PII detectado por marcadores. Uso: fluxo de contribuição.

    Nunca é usado para "consertar" linha do dataset commitado — lá a
    regra é rejeitar (ver schema.validar_linha).
    """
    if not isinstance(texto, str):
        raise TypeError("anonimizar_texto espera string")
    saida = _CPF_FORMATADO.sub("[CPF]", texto)
    saida = _CPF_SEQUENCIA.sub("[CPF]", saida)
    saida = _TELEFONE.sub("[TELEFONE]", saida)
    saida = _EMAIL.sub("[EMAIL]", saida)
    saida = _UUID.sub("[CHAVE]", saida)
    saida = _CNPJ.sub("[CNPJ]", saida)
    return saida
