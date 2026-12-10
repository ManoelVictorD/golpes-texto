"""Análise do dataset: métricas agregadas (fonte única da verdade).

O notebook e o dashboard consomem estas mesmas funções — por isso os
números do notebook, do dashboard e do metricas.json commitado são
idênticos. Qualquer divergência é falha de teste, não de arredondamento.
"""

from __future__ import annotations

from collections import Counter

from .normalize import tokens

VERSAO_METRICAS = 1


def calcular_metricas(linhas: list) -> dict:
    """Calcula todas as métricas agregadas do dataset validado."""
    total = len(linhas)
    if total == 0:
        raise ValueError("dataset vazio — nenhuma métrica a calcular")

    por_tipo = Counter(l["tipo_golpe"] for l in linhas)
    por_canal = Counter(l["canal"] for l in linhas)
    por_mes = Counter(l["data"][:7] for l in linhas)
    por_fonte = Counter(l["fonte"] for l in linhas)
    sinais = Counter(s for l in linhas for s in l["sinais"])

    contagem_termos = Counter()
    total_palavras = 0
    for linha in linhas:
        toks = tokens(linha["texto"])
        contagem_termos.update(toks)
        total_palavras += len(linha["texto"].split())

    com_link = sum(1 for l in linhas if l["dominio"])
    com_urgencia = sum(1 for l in linhas if "urgencia" in l["sinais"])
    pede_pagamento = sum(1 for l in linhas if "pede-pagamento" in l["sinais"])
    pede_dados = sum(1 for l in linhas if "pede-dados" in l["sinais"])
    pede_senha = sum(1 for l in linhas if "pede-senha-codigo" in l["sinais"])
    promessa = sum(1 for l in linhas if "promessa-dinheiro" in l["sinais"])
    medo = sum(1 for l in linhas if "medo-bloqueio" in l["sinais"])

    def pct(n: int) -> float:
        return round(100.0 * n / total, 1)

    # Termos por tipo de golpe: o vocabulário que distingue cada golpe.
    termos_por_tipo = {}
    for tipo in sorted(por_tipo):
        cont = Counter()
        for linha in linhas:
            if linha["tipo_golpe"] == tipo:
                cont.update(tokens(linha["texto"]))
        termos_por_tipo[tipo] = [
            {"termo": t, "ocorrencias": n}
            for t, n in cont.most_common(8)
        ]

    return {
        "versao_metricas": VERSAO_METRICAS,
        "total_mensagens": total,
        "tipos_golpe": len(por_tipo),
        "periodo": {
            "inicio": min(l["data"] for l in linhas),
            "fim": max(l["data"] for l in linhas),
        },
        "media_palavras_por_mensagem": round(total_palavras / total, 1),
        "total_palavras": total_palavras,
        "por_tipo": [
            {"tipo": t, "mensagens": n, "percentual": pct(n)}
            for t, n in por_tipo.most_common()
        ],
        "por_canal": [
            {"canal": c, "mensagens": n, "percentual": pct(n)}
            for c, n in por_canal.most_common()
        ],
        "serie_mensal": [
            {"mes": m, "mensagens": por_mes[m]}
            for m in sorted(por_mes)
        ],
        "por_fonte": [
            {"fonte": f, "mensagens": n}
            for f, n in por_fonte.most_common()
        ],
        "sinais": [
            {"sinal": s, "mensagens": n, "percentual": pct(n)}
            for s, n in sinais.most_common()
        ],
        "termos_frequentes": [
            {"termo": t, "ocorrencias": n, "mensagens": sum(
                1 for l in linhas if t in tokens(l["texto"]))}
            for t, n in contagem_termos.most_common(30)
        ],
        "termos_por_tipo": termos_por_tipo,
        "taxas": {
            "com_link_percentual": pct(com_link),
            "com_urgencia_percentual": pct(com_urgencia),
            "pede_pagamento_percentual": pct(pede_pagamento),
            "pede_dados_percentual": pct(pede_dados),
            "pede_senha_codigo_percentual": pct(pede_senha),
            "promessa_dinheiro_percentual": pct(promessa),
            "medo_bloqueio_percentual": pct(medo),
        },
        "dominios_ficcionalizados": len({l["dominio"] for l in linhas if l["dominio"]}),
    }
