"""Normalização de texto para análise (mesma lógica do checa-golpe).

O texto original nunca é alterado — a normalização produz uma forma
de trabalho usada só para contar termos e detectar sinais:
- minúsculas, remoção de acentos;
- homoglifos cirílicos/gregos mapeados para o latim (o golpe troca uma
  letra por uma parecida para esconder a palavra);
- caracteres invisíveis (zero-width, controles bidirecionais) removidos;
- marcadores ([NOME], [CPF]...) removidos da contagem de termos.
"""

from __future__ import annotations

import re
import unicodedata

HOMOGLIFOS = {
    # Cirílico → latim.
    "а": "a",
    "е": "e",
    "о": "o",
    "р": "p",
    "с": "c",
    "х": "x",
    "у": "y",
    "і": "i",
    "ј": "j",
    "ѕ": "s",
    "һ": "h",
    "ԁ": "d",
    "к": "k",
    "м": "m",
    "н": "h",
    "т": "t",
    "в": "b",
    "г": "r",
    # Grego → latim.
    "α": "a",
    "ε": "e",
    "ο": "o",
    "ρ": "p",
    "ν": "v",
    "κ": "k",
    "μ": "u",
    "ι": "i",
    "χ": "x",
    "τ": "t",
    "η": "n",
    "γ": "r",
    "ϲ": "c",
    # Latim estendido que parece ASCII.
    "ı": "i",
    "ſ": "s",
    "µ": "u",
}

_INVISIVEIS = re.compile(
    r"[\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff\u00ad\u180e\ufff9-\ufffb]"
)
_MARCADOR = re.compile(r"\[[A-ZÃÕ ]+\]")
_NAO_LETRA = re.compile(r"[^a-z0-9\s]+")

# Stopwords pt-BR para a contagem de termos (artigos, preposições,
# pronomes, verbos auxiliares e as palavras do próprio template).
_STOPWORDS_TEXTO = """
a ao aos as o os um uma uns umas de do da dos das em no na nos nas por pelo pela pelos pelas
para com sem sobre entre até após antes depois que e ou mas se como quando onde quem qual quais
seu sua seus suas meu minha meus minhas teu tua nosso nossa dele dela isto isso este esta esse essa
aquele aquela aquilo é são foi foram ser estar está estão era eram tem têm ter vai vão pode podem
deve devem preciso precisa precisam aqui agora hoje amanhã ontem só já não sim também muito mais
menos ainda por favor obrigado olá oi bom dia tarde noite prezado prezada senhor senhora você voce
seus seu sua tu lhe lhes ele ela eles elas nós vós
""".split()  # noqa: SIM905 - texto legível p/ revisão editorial
STOPWORDS = frozenset(_STOPWORDS_TEXTO)

# Termos que são parte do template/marcador e não dizem nada sobre o golpe.
TERMOS_IGNORADOS = frozenset(
    {
        "nome",
        "banco",
        "loja",
        "empresa",
        "servico",
        "corretora",
        "chave",
        "numero",
        "telefone",
        "cpf",
        "ficticio",
        "energia",
    }
)


def normalizar(texto: str) -> str:
    """Devolve a forma normalizada do texto (minúscula, sem acento)."""
    if not isinstance(texto, str):
        raise TypeError("normalizar espera string")
    saida = "".join(HOMOGLIFOS.get(c, c) for c in texto)
    saida = _INVISIVEIS.sub("", saida)
    saida = unicodedata.normalize("NFKD", saida)
    saida = "".join(c for c in saida if not unicodedata.combining(c))
    return saida.lower()


def tokens(texto: str) -> list:
    """Tokens de conteúdo: normalizado, sem marcador, sem stopword.

    Descarta tokens puramente numéricos (fragmentos de valores como
    "R$ 67,90" virariam "67"/"90" e poluíam a contagem) e compara as
    stopwords já normalizadas (sem acento), porque "não" vira "nao"
    na normalização.
    """
    normalizado = normalizar(texto)
    normalizado = _MARCADOR.sub(" ", normalizado)
    normalizado = _NAO_LETRA.sub(" ", normalizado)
    stopwords = {normalizar(p) for p in STOPWORDS}
    ignorados = {normalizar(p) for p in TERMOS_IGNORADOS}
    return [
        t
        for t in normalizado.split()
        if t not in stopwords and t not in ignorados and len(t) > 1 and not t.isdigit()
    ]
