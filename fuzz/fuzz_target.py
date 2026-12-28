"""Alvo de fuzzing A46: normalização e validação de linhas do dataset.

O texto de golpe é entrada externa (dataset e mensagens denunciadas). O
alvo alimenta `normalizar`/`tokens` (texto arbitrário) e `validar_linha`
(linha JSON arbitrária) com bytes aleatórios.

Exceções documentadas (únicas aceitas):
- DadoInvalidoError (ValueError): linha fora do contrato (fail-closed).
- TypeError: `normalizar` exige string.
Qualquer outra exceção é um crash e falha o fuzzing.
"""

import json
import os
import sys

import atheris

sys.path.insert(
    0,
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"),
)

from golpes_texto.normalize import normalizar, tokens  # noqa: E402
from golpes_texto.schema import DadoInvalidoError, validar_linha  # noqa: E402


def TestOneInput(data: bytes) -> None:
    text = data.decode("utf-8", errors="replace")
    try:
        normalizar(text)
    except TypeError:
        # Recusa prevista do contrato para entrada nao texto; qualquer
        # outra excecao sobe e reprova o fuzz.
        pass
    tokens(text)
    try:
        obj = json.loads(text)
    except ValueError:
        return
    if not isinstance(obj, dict):
        return
    try:
        validar_linha(obj)
    except DadoInvalidoError:
        # Linha fora do esquema e rejeitada de proposito; o fuzz prova
        # que a rejeicao e limpa, sem excecao vazada.
        pass


def main() -> None:
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
