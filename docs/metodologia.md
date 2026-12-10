# Metodologia — golpes-texto

## Validação da dor (6 perguntas, antes de codar)

1. **Quem tem a dor?** Quem recebe golpes por SMS/WhatsApp/e-mail e não sabe
   reconhecer o padrão — e quem constrói ferramentas de detecção (como o
   `checa-golpe`) sem um conjunto aberto de exemplos para treinar e testar.
2. **Qual é a dor, exatamente?** Os padrões linguísticos dos golpes brasileiros
   não estão catalogados em lugar nenhum: cada pessoa aprende sozinha, depois
   de quase cair; cada ferramenta testa no escuro.
3. **O que essa pessoa usa hoje no lugar?** Nada estruturado: alertas soltos
   na imprensa, prints de golpes em redes sociais, listas de "frases de golpe"
   sem schema, sem versão e sem reprodutibilidade.
4. **Quanto vale resolver?** Um golpe evitado vale o valor do golpe (dezenas a
   milhares de reais por vítima) — e um detector testado contra 120 exemplos
   rotulados vale mais que um detector testado contra zero.
5. **Por que ninguém resolveu?** Porque catalogar golpe exige lidar com dado
   sensível (mensagens reais têm dados de vítimas) — e ninguém queria assumir
   a anonimização. Este projeto resolve isso por construção (reconstruções +
   marcadores + domínios ficcionalizados).
6. **Como saberemos que resolveu?** Quando o dataset for consumido pelo
   `checa-golpe` como conjunto de regressão, e quando uma pessoa reconhecer
   um golpe pelo vocabulário catalogado aqui antes de clicar.

## Método de construção do dataset

1. **Levantamento dos padrões:** casos denunciados publicamente em 2026
   (ESET/Correios, BCB/Pix, imprensa de dezembro — ver `docs/fontes.md`).
2. **Reconstrução:** cada mensagem foi reescrita preservando o padrão
   linguístico (gatilho, pedido, prazo, canal) e substituindo todo dado
   identificável por marcador e todo domínio por ficção equivalente.
3. **Rotulagem:** cada mensagem recebeu 1+ sinais do vocabulário fechado
   (8 sinais) e um tipo (10 tipos) e canal (3 canais).
4. **Validação:** schema fail-closed + detector de PII em cada linha; 46
   testes automatizados, incluindo varredura de PII no bruto e no processado.

## Método de análise

- **Normalização:** minúsculas, sem acento, homoglifos mapeados para o
  latim, caracteres invisíveis removidos, marcadores e stopwords removidos,
  tokens puramente numéricos descartados (fragmentos de valores).
- **Frequência de termos:** contagem por token de conteúdo, com contagem de
  mensagens em que o termo aparece (não só ocorrências).
- **Padrões por tipo:** top 8 termos por tipo de golpe.
- **Evolução temporal:** contagem mensal (12 meses de 2026).
- **Sinais:** frequência de cada sinal no vocabulário fechado.
- **Reprodutibilidade:** as mesmas funções (`calcular_metricas`) alimentam
  notebook, dashboard e `metricas.json`; os testes comparam os três.

## Limites do método

- Reconstruções, não literais: o vocabulário é o do padrão, não o da
  mensagem original exata.
- Corpus balanceado por construção (12 por tipo): as proporções descrevem
  o dataset, não a prevalência real.
- Sem análise de erro de ortografia/homoglifo no corpus (o normalizador
  trata, mas o corpus não exemplifica).
