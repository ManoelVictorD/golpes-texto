"""Exportação para consumo pelo checa-golpe (compatibilidade de formato).

O checa-golpe analisa texto colado com heurísticas de sinais
(`src/lib/knowledge.ts` + `analyze.ts`). Este export entrega, por
mensagem do dataset, os mesmos campos que o motor dele entende:
tipo, canal, texto anonimizado e a lista de sinais — para que o
dataset possa virar conjunto de teste/regressão do motor, sem copiar
nenhum código ou dado dele.

Formato (dataset.json): {"versao": 1, "total": N, "mensagens": [...]}
Cada mensagem: {"id", "tipo_golpe", "canal", "data", "texto", "sinais",
"dominio" | null, "fonte"}.
"""

from __future__ import annotations

import json

VERSAO_EXPORT = 1


def celula_csv_segura(valor: object) -> object:
    """Neutraliza fórmula de planilha em célula CSV (auditoria 14/12).

    Célula de texto começando com = + - @ | (com ou sem espaço antes)
    ganha apóstrofo: quem abre o dataset em Excel/Sheets não executa
    fórmula plantada numa mensagem contribuída.
    """
    if isinstance(valor, str) and valor.lstrip()[:1] in ("=", "+", "-", "@", "|"):
        return "'" + valor
    return valor


def exportar_dataset(linhas: list) -> dict:
    """Monta o documento JSON de exportação a partir das linhas validadas."""
    mensagens = []
    for linha in linhas:
        mensagens.append(
            {
                "id": linha["id"],
                "tipo_golpe": linha["tipo_golpe"],
                "canal": linha["canal"],
                "data": linha["data"],
                "texto": linha["texto"],
                "sinais": list(linha["sinais"]),
                "dominio": linha["dominio"] or None,
                "fonte": linha["fonte"],
            }
        )
    return {"versao": VERSAO_EXPORT, "total": len(mensagens), "mensagens": mensagens}


def escrever_json(documento: dict, caminho: str) -> None:
    with open(caminho, "w", encoding="utf-8") as fh:
        json.dump(documento, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
