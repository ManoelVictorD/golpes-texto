"""Schema do dataset golpes-texto (fail-closed, baseline A9/A10).

Uma linha do dataset é um dicionário com exatamente estes campos.
Nada fora do contrato entra no dataset processado: linha fora do
contrato aborta o pipeline com mensagem clara — nunca é descartada
em silêncio nem "corrigida" por adivinhação.
"""

from __future__ import annotations

TIPOS_GOLPE = (
    "correios-entrega",
    "decimo-terceiro",
    "falsa-central-bancaria",
    "falso-promotor",
    "premio-sorteio",
    "emprego-falso",
    "boleto-falso",
    "suporte-falso",
    "investimento-falso",
    "pix-errado",
)

CANAIS = ("sms", "whatsapp", "email")

SINAIS_VALIDOS = (
    "urgencia",
    "medo-bloqueio",
    "pede-dados",
    "pede-senha-codigo",
    "pede-pagamento",
    "promessa-dinheiro",
    "link-suspeito",
    "remetente-incompativel",
)

FONTES_VALIDAS = (
    "eset-correios-2026-12",
    "bc-fraudes-pix-2026",
    "anpd-2026",
    "imprensa-2026-12",
    "denuncia-publica-2026",
)

CAMPOS = (
    "id",
    "tipo_golpe",
    "canal",
    "data",
    "texto",
    "sinais",
    "dominio",
    "fonte",
)

# Intervalo de datas aceito: só 2026 (regra de atualidade do programa).
DATA_MINIMA = "2026-01-01"
DATA_MAXIMA = "2026-12-31"

TEXTO_MIN_PALAVRAS = 5
TEXTO_MAX_CARACTERES = 2000


class DadoInvalidoError(ValueError):
    """Linha do dataset fora do contrato esperado."""


def validar_linha(linha: dict, contexto: str = "") -> dict:
    """Valida uma linha do dataset e a devolve normalizada.

    Regras (fail-closed):
    - exatamente os campos do schema (nem a mais, nem a menos);
    - id no formato GT-NNN, único (a unicidade é checada em validar_dataset);
    - tipo_golpe, canal e fonte dentro dos vocabulários fechados;
    - data em 2026, formato AAAA-MM-DD válido;
    - texto com 5+ palavras e até 2000 caracteres;
    - sinais: 1+ sinais, todos no vocabulário, sem repetição;
    - dominio vazio ou domínio ficcionalizado (nunca domínio real de
      marca — ver anonymize.Dominios: a lista de domínios reais
      proibidos é checada aqui);
    - texto sem PII (ver anonymize.contem_pii).
    """
    from .anonymize import DOMINIOS_REAIS_PROIBIDOS, contem_pii

    prefixo = f"[{contexto}] " if contexto else ""
    if not isinstance(linha, dict):
        raise DadoInvalidoError(f"{prefixo}linha não é um objeto")
    extras = sorted(set(linha) - set(CAMPOS))
    if extras:
        raise DadoInvalidoError(f"{prefixo}campos fora do schema: {extras}")
    for campo in CAMPOS:
        if campo not in linha:
            raise DadoInvalidoError(f"{prefixo}campo ausente: {campo}")
        if linha[campo] is None:
            raise DadoInvalidoError(f"{prefixo}campo nulo: {campo}")

    ident = linha["id"]
    if not isinstance(ident, str) or not ident.startswith("GT-"):
        raise DadoInvalidoError(f"{prefixo}id inválido: {ident!r}")
    try:
        numero = int(ident[3:])
    except ValueError:
        raise DadoInvalidoError(f"{prefixo}id inválido: {ident!r}") from None
    if not 1 <= numero <= 999 or len(ident) != 6:
        raise DadoInvalidoError(f"{prefixo}id inválido: {ident!r}")

    if linha["tipo_golpe"] not in TIPOS_GOLPE:
        raise DadoInvalidoError(
            f"{prefixo}tipo_golpe inválido: {linha['tipo_golpe']!r}"
        )
    if linha["canal"] not in CANAIS:
        raise DadoInvalidoError(f"{prefixo}canal inválido: {linha['canal']!r}")
    if linha["fonte"] not in FONTES_VALIDAS:
        raise DadoInvalidoError(f"{prefixo}fonte inválida: {linha['fonte']!r}")

    data = linha["data"]
    if not isinstance(data, str) or len(data) != 10:
        raise DadoInvalidoError(f"{prefixo}data inválida: {data!r}")
    ano, mes, dia = data[0:4], data[5:7], data[8:10]
    if data[4] != "-" or data[7] != "-" or not (ano + mes + dia).isdigit():
        raise DadoInvalidoError(f"{prefixo}data inválida: {data!r}")
    if not (1 <= int(mes) <= 12 and 1 <= int(dia) <= 31):
        raise DadoInvalidoError(f"{prefixo}data inválida: {data!r}")
    if not DATA_MINIMA <= data <= DATA_MAXIMA:
        raise DadoInvalidoError(f"{prefixo}data fora de 2026: {data!r}")

    texto = linha["texto"]
    if not isinstance(texto, str):
        raise DadoInvalidoError(f"{prefixo}texto não é string")
    if len(texto) > TEXTO_MAX_CARACTERES:
        raise DadoInvalidoError(f"{prefixo}texto acima de 2000 caracteres")
    if len(texto.split()) < TEXTO_MIN_PALAVRAS:
        raise DadoInvalidoError(f"{prefixo}texto com menos de 5 palavras")
    achados = contem_pii(texto)
    if achados:
        raise DadoInvalidoError(f"{prefixo}PII no texto: {achados}")

    sinais = linha["sinais"]
    if not isinstance(sinais, str) or not sinais.strip():
        raise DadoInvalidoError(f"{prefixo}sinais vazios")
    lista_sinais = sinais.split("|")
    if len(lista_sinais) != len(set(lista_sinais)):
        raise DadoInvalidoError(f"{prefixo}sinais repetidos: {sinais!r}")
    for sinal in lista_sinais:
        if sinal not in SINAIS_VALIDOS:
            raise DadoInvalidoError(f"{prefixo}sinal inválido: {sinal!r}")

    dominio = linha["dominio"]
    if not isinstance(dominio, str):
        raise DadoInvalidoError(f"{prefixo}dominio não é string")
    if dominio:
        if dominio in DOMINIOS_REAIS_PROIBIDOS:
            raise DadoInvalidoError(
                f"{prefixo}dominio real de marca proibido: {dominio!r}"
            )
        if " " in dominio or "/" in dominio or dominio.startswith("http"):
            raise DadoInvalidoError(f"{prefixo}dominio malformado: {dominio!r}")
        if "." not in dominio:
            raise DadoInvalidoError(f"{prefixo}dominio sem TLD: {dominio!r}")
    # Se há link no texto, o domínio tem que estar declarado.
    if "link-suspeito" in lista_sinais and not dominio:
        raise DadoInvalidoError(
            f"{prefixo}sinal link-suspeito sem dominio declarado"
        )

    return {
        "id": ident,
        "tipo_golpe": linha["tipo_golpe"],
        "canal": linha["canal"],
        "data": data,
        "texto": texto.strip(),
        "sinais": lista_sinais,
        "dominio": dominio,
        "fonte": linha["fonte"],
    }


def validar_dataset(linhas: list) -> list:
    """Valida todas as linhas; checa unicidade de id. Devolve normalizadas."""
    validadas = [validar_linha(l, f"linha {i + 1}") for i, l in enumerate(linhas)]
    ids = [l["id"] for l in validadas]
    if len(ids) != len(set(ids)):
        duplicados = sorted({i for i in ids if ids.count(i) > 1})
        raise DadoInvalidoError(f"ids duplicados: {duplicados}")
    return validadas
