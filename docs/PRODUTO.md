# Produto: golpes-texto: Os padrões linguísticos das mensagens de golpe brasileiras



## Persona
Quem sente a dor que este projeto resolve, no contexto de uso real
descrito no README. Sem persona inventada além do uso documentado.

## Métrica de sucesso
A tarefa principal conclui sem erro e sem vazamento: suíte verde,
console limpo, demonstração abrindo e fluxo principal executável de
ponta a ponta por um usuário novo seguindo o "Como usar".

## Critérios de aceite
- Fluxo principal funciona como documentado, com estados de erro claros.
- Nenhum dado sai do dispositivo/serviço sem necessidade declarada
  (ver PRIVACY.md quando aplicável).
- Acessível por teclado, com foco visível e movimento reduzido.
- Regressão coberta por teste automatizado no CI.

## ESP-01 Produto: árvore de oportunidade e solução (OST)

North Star (definição registrada, sem telemetria afirmada): mensagens de golpe classificadas ou usadas em treino a partir do dataset aberto por mês, definição registrada sem telemetria coletada hoje.

Oportunidades a partir da dor real:
- cada ferramenta de detecção treina e testa no escuro por falta de dataset aberto brasileiro
- a pessoa aprende o vocabulário do golpe só depois de quase cair nele
- golpe sazonal de dezembro chega sem catálogo do padrão linguístico
- exemplo real expõe vítima se for publicado sem anonimização

Soluções comparadas:

| Solução | Decisão | Motivo |
|---|---|---|
| dataset anonimizado de 120 mensagens em 10 tipos e 3 canais com notebook e dashboard dos mesmos números | adotada | mesmas funções geram tudo, sem divergência entre artefatos |
| coleta contínua de mensagens reais enviadas por usuários | descartada por enquanto | risco de dado pessoal e de consentimento sem processo maduro |
| dataset sintético gerado por modelo de linguagem | adiada como complemento rotulado | pode não reproduzir o vocabulário real e contaminaria as métricas |
| lista de palavras suspeitas sem contexto | descartada | urgência e pedido importam mais que palavra isolada |

Hipótese: urgência é o sinal mais ensinável para reconhecimento rápido. Teste de suposição: mostrar 10 exemplos anonimizados a 5 pessoas e pedir o sinal principal; limiar hipotético de 4 em 5 nomeando prazo curto ou pedido de pagamento. Sem amostra coletada.

## ESP-01 Produto: Kano (hipótese, sem amostra)

Classificação hipotética de produto, sem questionário aplicado e sem coeficiente inventado. Regra: funcionalidade Obrigatória incompleta reprova o lançamento; Indiferente e Reversa só permanecem com a justificativa registrada na tabela.

| Funcionalidade | Classe Kano | Justificativa |
|---|---|---|
| anonimização com domínios ficcionalizados | Obrigatória | exemplo não pode expor vítima nem divulgar link ativo de golpe |
| mesmos números em dataset, notebook e dashboard provados por teste | Obrigatória | divergência entre artefatos destrói a credibilidade |
| filtros por tipo e canal no dashboard | Unidimensional | exploração melhora com a granularidade do filtro |
| métricas de sinais como urgência, link e pedido de senha | Unidimensional | quanto mais sinais medidos, melhor o treino de detecção |
| nuvem de termos e linha do tempo sazonal | Atrativa | revela padrão de dezembro que a tabela esconde |
| notebook reproduzível célula a célula | Atrativa | quem estuda dados refaz a análise inteira |
| runtime só com biblioteca padrão do Python | Indiferente | invisível para o leitor; justificado por reprodutibilidade |
| contagem bruta de palavras sem contexto | Indiferente | curiosidade útil, não decide uso; mantida como apoio |
| publicar mensagens reais sem anonimizar | Reversa | expõe vítima e pode espalhar link de golpe; proibido |
| classificador que promete bloquear golpe com certeza | Reversa | dataset de estudo não sustenta promessa de bloqueio; fora do escopo |

## ESP-01 Produto: CD3 (custo de atraso dividido pela duração)

Custo de atraso por semana em ordem de grandeza declarada como estimativa de produto (unidade relativa de 1 a 10), sem dado financeiro medido. Duração até resultado utilizável em semanas. Fila ordenada da maior para a menor razão.

| Item candidato | Custo de atraso por semana (estimativa) | Duração até utilizável (semanas) | CD3 |
|---|---:|---:|---:|
| guia de leitura dos sinais para uso em palestra de prevenção | 9 | 1 | 9,00 |
| expansão para novos tipos sazonais com o mesmo schema | 8 | 2 | 4,00 |
| exportação em formato pronto para treino de classificador | 7 | 2 | 3,50 |
| comparativo de vocabulário entre canais SMS, WhatsApp e e-mail | 5 | 2 | 2,50 |
| validador de contribuição externa com checagem de anonimização | 6 | 3 | 2,00 |

## ESP-01 Produto: pré-mortem

Premissa: daqui a um ano o produto fracassou de forma espetacular e pública. Causas plausíveis específicas e a resposta de cada uma:

- Causa: dataset é tratado como amostra estatística do Brasil inteiro. Resposta: mitigação: tamanho e desenho declarados junto às métricas; dono: mantenedor.
- Causa: golpista usa o catálogo para variar o vocabulário e fugir da detecção. Resposta: decisão: valor de prevenção pública supera o risco, sinais estruturais mudam devagar; dono: mantenedor.
- Causa: exemplo anonimizado ainda permite identificar a vítima pelo contexto. Resposta: sinal precoce: revisão manual de exemplos novos; mitigação: ficcionalizar domínios e valores; dono: mantenedor.
- Causa: dashboard e notebook divergem após atualização do dataset. Resposta: mitigação: testes que comparam metricas.json e o JSON embutido; dono: mantenedor.
- Causa: sazonalidade de dezembro é lida como regra permanente. Resposta: mitigação: linha do tempo com meses e ressalva de desenho do dataset; dono: mantenedor.
