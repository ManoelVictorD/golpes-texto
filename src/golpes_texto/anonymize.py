"""Anonimização (LGPD art. 12 + baseline B7/A11).

O dataset já nasce anonimizado: as mensagens são reconstruções de
padrões denunciados publicamente, com marcadores no lugar de qualquer
dado identificável. Este módulo é a segunda barreira: detecta PII que
tenha escapado para o dataset (o schema chama contem_pii em cada linha)
e anonimiza texto arbitrário (ex.: contribuição futura) antes de ele
entrar no dataset.

Regra: PII detectado = linha rejeitada, nunca "limpa em silêncio".
anonimizar_texto() existe para o fluxo de contribuição documentado no
DATA-CARD.md — e seus testes provam que nada escapa. A invariante do
fluxo é: contem_pii(anonimizar_texto(x)) == [] para todo x (auditoria
12/12, frente 3: nome após saudação e URL de marca também são
redigidos, não só detectados).
"""

from __future__ import annotations

import re
import unicodedata

try:  # homoglifos cirílicos/gregos já mapeados para a análise de termos
    from .normalize import HOMOGLIFOS
except ImportError:  # import como módulo solto (fuzz/scripts)
    HOMOGLIFOS = {}

# Marcadores permitidos no dataset (o único "dado pessoal" que aparece).
MARCADORES_PERMITIDOS = (
    "[NOME]",
    "[NOME FICTICIO]",
    "[CPF]",
    "[TELEFONE]",
    "[BANCO]",
    "[LOJA]",
    "[EMPRESA]",
    "[SERVICO]",
    "[CORRETORA]",
    "[CHAVE]",
    "[NUMERO]",
    "[EMPRESA DE ENERGIA]",
)

# Domínios reais de marcas — NUNCA podem aparecer no dataset. Os domínios
# do dataset são ficcionalizados (preservam o padrão: TLD suspeito,
# typosquatting) para que o dataset não difame nem replique infraestrutura
# real de golpe.
DOMINIOS_REAIS_PROIBIDOS = frozenset(
    {
        "correios.com.br",
        "www.correios.com.br",
        "correios.com",
        "gov.br",
        "www.gov.br",
        "receita.fazenda.gov.br",
        "caixa.gov.br",
        "bb.com.br",
        "bradesco.com.br",
        "itau.com.br",
        "santander.com.br",
        "nubank.com.br",
        "inter.com.br",
        "mercadolivre.com.br",
        "amazon.com.br",
        "shopee.com.br",
        "whatsapp.com",
        "instagram.com",
        "facebook.com",
        "gmail.com",
    }
)

# CPF: grupos 3-3-3-2 com QUALQUER separador comum entre os grupos
# (ponto, hífen, barra, underscore, espaço — "123-456-789-09",
# "123/456/789/09", "123_456_789_09" são o mesmo CPF ofuscado) ou
# 11 dígitos seguidos. Dígitos repetidos também são PII em potencial.
_CPF_FORMATADO = re.compile(r"\b\d{3}[-./_ ]\d{3}[-./_ ]\d{3}[-./_ ]\d{2}\b")
_CPF_SEQUENCIA = re.compile(r"(?<!\d)\d{11}(?!\d)")

# Telefone brasileiro: com/sem DDI (+55), DDD com/sem parênteses e
# separadores espaço/ponto/hífen entre os grupos ("+55 11 99999 9999",
# "11.99999.9999", "11 99999 9999"). A sequência nua cobre 10–13
# dígitos: 10/11 sem DDI, 12/13 com DDI ("5511999999999"). 14 dígitos
# são CNPJ e 15/16 são cartão — nenhum deles cai aqui. (?<!\d) impede
# casar um pedaço de CEP/CPF/cartão como se fosse telefone.
_TELEFONE = re.compile(
    r"(?<!\d)(?:\+55[\s.-]?)?\(?\d{2}\)?[\s.-]?\d{4,5}[\s.-]\d{4}\b"
    r"|(?<!\d)\d{10,13}(?!\d)"
)

# RG: 12.345.678-9, 12 345 678 9 (espaços) e variantes com hífen.
_RG = re.compile(r"\b\d{1,3}[. ]\d{3}[. ]\d{3}[- ][0-9Xx]\b")

# Cartão: 16 dígitos (4-4-4-4), Amex 15 (4-6-5) e Diners 14 (4-6-4),
# com espaço/hífen/ponto entre os grupos ou nus (15/16). As bordas
# (?<!\d)/(?!\d) impedem casar dentro de sequências maiores (boleto).
_CARTAO = re.compile(
    r"(?<!\d)(?:\d{4}[ .-]\d{4}[ .-]\d{4}[ .-]\d{4}"
    r"|\d{4}[ .-]\d{6}[ .-]\d{5}"
    r"|\d{4}[ .-]\d{6}[ .-]\d{4}"
    r"|\d{15,16})(?!\d)"
)

# E-mail, inclusive ofuscado com "[arroba]"/"(arroba)"/"arroba" no
# lugar do @. Homoglifo no domínio ("gmаil.com" com а cirílico) é
# resolvido antes, na normalização para detecção.
_EMAIL = re.compile(
    r"\b[A-Za-z0-9._%+-]+@"
    r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)+\b"
)
_EMAIL_ARROBA = re.compile(
    r"\b[A-Za-z0-9._%+-]+\s*(?:\[arroba\]|\(arroba\)|\[at\]|\(at\)|\barroba\b)"
    r"\s*[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)+\b",
    re.IGNORECASE,
)

# Chave Pix aleatória (UUID) e CNPJ. O CNPJ alfanumérico (novo formato
# a partir de 2026: 12 caracteres [0-9A-Z] + 2 dígitos verificadores,
# ex.: 12.ABC.345/01DE-35) também é PII de empresa identificável.
_UUID = re.compile(
    r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b",
    re.IGNORECASE,
)
_CNPJ = re.compile(r"\b[0-9A-Z]{2}\.[0-9A-Z]{3}\.[0-9A-Z]{3}/[0-9A-Z]{4}-\d{2}\b")
# CNPJ sem formatação: 14 dígitos, ou alfanumérico nu (exige letra E
# dígito nos 12 primeiros para não casar palavra/código qualquer).
_CNPJ_SEQUENCIA = re.compile(
    r"(?<!\d)\d{14}(?!\d)"
    r"|(?<![0-9A-Z])(?=[0-9A-Z]{12}\d{2}(?![0-9A-Z]))"
    r"(?=[0-9A-Z]*[A-Z])(?=[0-9A-Z]*\d)[0-9A-Z]{12}\d{2}"
)

# Boleto: linha digitável (47 dígitos, grupos com espaço/ponto) e código
# de barras (44) / arrecadação (48). Sequência nua de 44/47/48 dígitos ou
# grupos separados por espaço/ponto somando esses totais — o padrão de
# grupos exige pelo menos 5 grupos para não casar telefone/cartão.
_BOLETO_SEQUENCIA = re.compile(r"(?<!\d)\d{44}(?!\d)|(?<!\d)\d{47,48}(?!\d)")
# Candidato agrupado (espaço/ponto/hífen entre grupos); só é boleto se o
# total de dígitos for 44, 47 ou 48 — conferido em _eh_boleto_agrupado.
_BOLETO_GRUPOS = re.compile(r"(?<!\d)(?:\d+[. \-]\s*){3,}\d+(?!\d)")


def _eh_boleto_agrupado(trecho: str) -> bool:
    return sum(c.isdigit() for c in trecho) in (44, 47, 48)


def _achar_boleto(texto: str) -> bool:
    if _BOLETO_SEQUENCIA.search(texto):
        return True
    return any(_eh_boleto_agrupado(m.group(0)) for m in _BOLETO_GRUPOS.finditer(texto))


# Agência/conta com palavra-chave: "Agência 1234 conta 56789-0",
# "ag 1234-5 cc 123456", "conta corrente 12345-6". Exige a palavra-chave
# para não casar qualquer número solto.
_AGENCIA_CONTA = re.compile(
    r"\b(?:ag[êe]ncia|ag\.?|conta(?:\s+corrente|\s+poupan[çc]a)?|cc|c/c)"
    r"[:\s]*\d{3,}(?:[- ]\d)?\b",
    re.IGNORECASE,
)

# Data de nascimento com palavra-chave: "Nascimento 12/03/1985",
# "nascido em 12.03.1985", "data de nascimento: 1985-03-12".
_NASCIMENTO = re.compile(
    r"\b(?:data\s+de\s+)?(?:nascimento|nascido|nascida|anivers[áa]rio)"
    r"\b[^0-9]{0,12}(?:\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}|\d{4}-\d{2}-\d{2})",
    re.IGNORECASE,
)

# Nome próprio capitalizado em contexto de conta/titular (fora de
# saudação): "Conta de João Silva foi bloqueada", "titular Maria Souza",
# "em nome de Carlos Pereira". Exige 2+ palavras capitalizadas (nome +
# sobrenome) após a palavra de contexto — "conta do Banco Central" é
# falso positivo aceitável (fail-closed, revisão humana).
_NOME_CONTEXTO = re.compile(
    r"\b(?i:conta|titular|cliente|benefici[áa]rio|em nome|nome)"
    r"\s+(?i:de|do|da|:)\s*"
    r"(?P<nome>[A-ZÀ-ÖØ-Þ][^\W\d_]+(?:\s+(?:de|da|do|dos|das)\s+[^\W\d_]+|\s+[A-ZÀ-ÖØ-Þ][^\W\d_]+)+)",
)

# Placa de veículo: Mercosul (ABC1D23) e formato antigo (ABC-1234).
_PLACA = re.compile(r"\b[A-Za-z]{3}-?\d[A-Za-z0-9]\d{2}\b")

# CEP: 01310-100 (e "CEP 01310100" com a palavra-chave).
_CEP = re.compile(r"\b\d{5}-\d{3}\b|\bcep[:\s]*\d{5}-?\d{3}\b", re.IGNORECASE)

# URL/domínio real de marca em qualquer forma: com/sem esquema, com
# subdomínio (login.correios.com.br), www, userinfo
# (URL-com-userinfo), porta e caminho. O domínio ficcionalizado
# do dataset (rastreio-correios-pagamento.site) NÃO casa: a marca tem
# que ser um rótulo inteiro seguido do TLD real, não pedaço de rótulo.
_DOMINIOS_BASE = sorted(
    {d.removeprefix("www.") for d in DOMINIOS_REAIS_PROIBIDOS},
    key=len,
    reverse=True,
)
_URL_MARCA = re.compile(
    r"(?<![A-Za-z0-9-])(?:https?://(?:[^\s/@]+@)?)?"
    r"(?:[A-Za-z0-9-]+\.)*"
    r"(?:" + "|".join(re.escape(d) for d in _DOMINIOS_BASE) + r")"
    r"(?::\d{1,5})?(?:/[^\s]*)?",
    re.IGNORECASE,
)

# Nome próprio após saudação: "Olá João,", "Oi Carlos,", "Prezado(a)
# Carlos,", "Olá carlos," (minúsculo também é nome). Palavras comuns
# após saudação ("Prezado cliente,", "Olá pessoal,") não são nome.
# Nome capitalizado/acentuado casa com ou sem vírgula; nome minúsculo
# só com vírgula depois (senão "olá sua conta" viraria falso positivo).
_SAUDACAO = (
    r"(?:Ol[aá]|Oi|Prezado\(a\)|Prezada\(o\)|Prezado|Prezada|"
    r"Bom dia|Boa tarde|Boa noite|Sr\.?|Sra\.?|Senhor|Senhora)"
)
_LETRA = r"[^\W\d_]"
_NOME = _LETRA + r"(?:['-]" + _LETRA + r"|" + _LETRA + r"){1,}"
_NOME_CAPITALIZADO = re.compile(
    r"\b(?P<saudacao>" + _SAUDACAO + r")\s+"
    r"(?P<nome>[A-ZÀ-ÖØ-Þ]" + _LETRA + r"+(?:['-]" + _LETRA + r"+)?)\b"
)
_NOME_MINUSCULO = re.compile(r"\b(?P<saudacao>" + _SAUDACAO + r")\s+(?P<nome>" + _NOME + r")\s*,")
_NAO_E_NOME = frozenset(
    {
        "cliente",
        "clientes",
        "pessoal",
        "senhor",
        "senhora",
        "amigo",
        "amiga",
        "usuario",
        "usuário",
        "titular",
        "beneficiario",
        "beneficiário",
        "contribuinte",
        "voce",
        "você",
        "todos",
        "todas",
        "equipe",
        "time",
        "gente",
        "aqui",
        "sou",
        "tudo",
        "bem",
        "sua",
        "seu",
        "minha",
        "meu",
        "nossa",
        "nosso",
        "da",
        "do",
        "de",
    }
)


def _achar_nome(texto: str):
    """Match de nome após saudação (ou None), ignorando palavra comum."""
    for padrao in (_NOME_CAPITALIZADO, _NOME_MINUSCULO):
        for m in padrao.finditer(texto):
            if m.group("nome").lower() not in _NAO_E_NOME:
                return m
    return None


def _sem_marcadores(texto: str) -> str:
    """Remove os marcadores permitidos antes da varredura de PII."""
    saida = texto
    for marcador in MARCADORES_PERMITIDOS:
        saida = saida.replace(marcador, " ")
    return saida


# Caracteres invisíveis/de formato: zero-width, marcas de direção
# (LRM/RLM/ALM), controles bidirecionais e isolados, CGJ (U+034F),
# seletores de variação (U+FE0F etc.), soft hyphen, tag characters.
_INVISIVEIS = (
    r"\u00ad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180e"
    r"\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u206f"
    r"\u3164\ufe00-\ufe0f\ufeff\uffa0\ufff9-\ufffb"
    r"\U000e0001\U000e0020-\U000e007f\U000e0100-\U000e01ef"
)
_HOMOGLIFO_TABLE = {ord(k): v for k, v in HOMOGLIFOS.items()}
_INVISIVEL_ENTRE_DIGITOS = re.compile(r"(?<=\d)[" + _INVISIVEIS + r"]+(?=\d)")
_INVISIVEL = re.compile(r"[" + _INVISIVEIS + r"]")


def _normalizar_para_deteccao(texto: str) -> str:
    """Normaliza o texto SÓ para a detecção de PII (A21, passadas 4+).

    Um atacante pode ofuscar o PII com caracteres que o olho não vê:
    dígitos fullwidth ("１１２２..."), invisíveis entre saudação e nome
    ("Olá\\u200eCarlos", LRM/CGJ/variation selector/bidi) ou no meio
    dos dígitos ("1\\u200b23.456.789-09", "123\\u200e456..."), e
    homoglifos ("gmаil.com" com а cirílico). NFKC converte fullwidth
    para ASCII; homoglifos viram a letra latina; invisível entre
    dígitos é REMOVIDO (junta os dígitos de novo) e os demais viram
    espaço (não são removidos — "Olá\\u200bCarlos" sem o espaço
    viraria "OláCarlos" e o padrão de nome deixaria de casar).
    """
    saida = unicodedata.normalize("NFKC", texto)
    if HOMOGLIFOS:
        saida = saida.translate(_HOMOGLIFO_TABLE)
    saida = _INVISIVEL_ENTRE_DIGITOS.sub("", saida)
    return _INVISIVEL.sub(" ", saida)


def _eh_dominio_de_email(texto: str, inicio: int) -> bool:
    """True se o domínio de marca é só o domínio de um e-mail escrito
    ("joao@gmail.com", "joao [arroba] gmail.com") — aí o achado é
    e-mail, não URL. Com esquema/userinfo ("URL-com-userinfo")
    continua sendo URL de marca."""
    antes = texto[:inicio].rstrip().lower()
    return antes.endswith(("@", "[arroba]", "(arroba)", "arroba"))


def _achar_url_marca(texto: str):
    for m in _URL_MARCA.finditer(texto):
        if "://" in m.group(0) or not _eh_dominio_de_email(texto, m.start()):
            return m
    return None


def contem_pii(texto: str) -> list:
    """Devolve a lista de tipos de PII encontrados no texto (vazia = limpo).

    Fail-closed: qualquer achado rejeita a linha. O detector é
    conservador de propósito — um falso positivo custa uma revisão
    humana, um falso negativo custa um vazamento.
    """
    if not isinstance(texto, str):
        return ["tipo-invalido"]
    limpo = _normalizar_para_deteccao(_sem_marcadores(texto))
    achados = []
    if _CPF_FORMATADO.search(limpo) or _CPF_SEQUENCIA.search(limpo):
        achados.append("cpf")
    if _TELEFONE.search(limpo):
        achados.append("telefone")
    if _EMAIL.search(limpo) or _EMAIL_ARROBA.search(limpo):
        achados.append("email")
    if _UUID.search(limpo):
        achados.append("chave-pix-uuid")
    if _CNPJ.search(limpo) or _CNPJ_SEQUENCIA.search(limpo):
        achados.append("cnpj")
    if _RG.search(limpo):
        achados.append("rg")
    if _CARTAO.search(limpo):
        achados.append("cartao")
    if _PLACA.search(limpo):
        achados.append("placa")
    if _CEP.search(limpo):
        achados.append("cep")
    if _achar_url_marca(limpo):
        achados.append("url-marca-real")
    if _achar_boleto(limpo):
        achados.append("boleto")
    if _AGENCIA_CONTA.search(limpo):
        achados.append("agencia-conta")
    if _NASCIMENTO.search(limpo):
        achados.append("data-nascimento")
    if _achar_nome(limpo) or _NOME_CONTEXTO.search(limpo):
        achados.append("nome-proprio-suspeito")
    return achados


def anonimizar_texto(texto: str) -> str:
    """Substitui PII detectado por marcadores. Uso: fluxo de contribuição.

    Nunca é usado para "consertar" linha do dataset commitado — lá a
    regra é rejeitar (ver schema.validar_linha). O texto passa pela mesma
    normalização da detecção (NFKC + homoglifos + invisíveis), por isso
    a saída pode diferir do original em caracteres de compatibilidade —
    o PII ofuscado é redigido do mesmo jeito. TUDO que contem_pii
    detecta é redigido aqui (inclusive nome após saudação e URL de
    marca): contem_pii(anonimizar_texto(x)) == [].
    """
    if not isinstance(texto, str):
        raise TypeError("anonimizar_texto espera string")
    saida = _normalizar_para_deteccao(texto)

    # Ordem importa: padrões mais específicos/longos primeiro, para um
    # pedaço de CNPJ/cartão/CEP não ser comido como telefone/CPF.
    def _trocar_url(m: re.Match) -> str:
        if "://" in m.group(0) or not _eh_dominio_de_email(m.string, m.start()):
            return "[URL]"
        return m.group(0)  # domínio de e-mail: quem redige é o padrão de e-mail

    saida = _URL_MARCA.sub(_trocar_url, saida)
    saida = _EMAIL.sub("[EMAIL]", saida)
    saida = _EMAIL_ARROBA.sub("[EMAIL]", saida)
    saida = _URL_MARCA.sub(_trocar_url, saida)
    saida = _BOLETO_GRUPOS.sub(
        lambda m: "[BOLETO]" if _eh_boleto_agrupado(m.group(0)) else m.group(0), saida
    )
    saida = _BOLETO_SEQUENCIA.sub("[BOLETO]", saida)
    saida = _NASCIMENTO.sub("[NASCIMENTO]", saida)
    saida = _AGENCIA_CONTA.sub("[CONTA]", saida)
    saida = _CNPJ.sub("[CNPJ]", saida)
    saida = _CNPJ_SEQUENCIA.sub("[CNPJ]", saida)
    saida = _CARTAO.sub("[CARTAO]", saida)
    saida = _CPF_FORMATADO.sub("[CPF]", saida)
    saida = _CPF_SEQUENCIA.sub("[CPF]", saida)
    saida = _RG.sub("[RG]", saida)
    saida = _CEP.sub("[CEP]", saida)
    saida = _PLACA.sub("[PLACA]", saida)
    saida = _TELEFONE.sub("[TELEFONE]", saida)
    saida = _UUID.sub("[CHAVE]", saida)

    # Nome em contexto de conta/titular: mantém o contexto, troca o nome.
    def _trocar_contexto(m: re.Match) -> str:
        inicio, fim = m.span("nome")
        return m.group(0)[: inicio - m.start()] + "[NOME]" + m.group(0)[fim - m.start() :]

    saida = _NOME_CONTEXTO.sub(_trocar_contexto, saida)
    # Nome após saudação: mantém a saudação, troca só o nome.
    for padrao in (_NOME_CAPITALIZADO, _NOME_MINUSCULO):

        def _trocar(m: re.Match) -> str:
            if m.group("nome").lower() in _NAO_E_NOME:
                return m.group(0)
            inicio, fim = m.span("nome")
            return m.group(0)[: inicio - m.start()] + "[NOME]" + m.group(0)[fim - m.start() :]

        saida = padrao.sub(_trocar, saida)
    return saida
