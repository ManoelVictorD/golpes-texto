# Resposta a Incidente — golpes-texto

## Se você encontrou algo

1. **PII real no dataset** (nome, CPF, telefone, e-mail de pessoa real, ou
   domínio real de golpista/marca): reporte por e-mail para
   victorduarterabelo@gmail.com — **não abra issue pública** com o dado.
2. **Vulnerabilidade no código ou no CI:** mesmo canal, assunto
   `[golpes-texto] Vulnerabilidade — <resumo>`.

## O que acontece depois (prazos)

| Etapa | Quem | Prazo |
|---|---|---|
| Confirmar o recebimento | Mantenedor | até 5 dias úteis |
| Conter (remover a linha / reverter o commit / fechar o vetor) | Mantenedor | P0 (PII ou segredo): até 24h |
| Corrigir (fix + testes de regressão + re-verificação) | Mantenedor | P0: até 24h; alta: até 7 dias |
| Comunicar (o que aconteceu, o que foi feito) | Mantenedor | junto com a correção, no CHANGELOG/issue |
| Registrar (post-mortem curto: causa, correção, prevenção) | Mantenedor | até 7 dias após a correção |

## Contenção específica deste projeto

- **PII no dataset:** remover a linha do CSV bruto, regenerar processado +
  métricas + dashboard + notebook, rodar a suíte completa e republicar.
  O histórico do Git é público: se o PII já foi publicado, a remoção do
  arquivo não apaga o histórico — avaliar rewrite do histórico ou, se o
  dado for sensível, acionar o GitHub para remoção.
- **Segredo commitado:** tratar como comprometido — revogar/rotacionar
  primeiro, remover depois. Nunca só "apagar do histórico".
- **Dashboard comprometido:** remover o `docs/` do ar (desabilitar o
  Pages) até a correção estar verificada, e só então republicar.

## Sem plano B para dado pessoal

O dataset não contém dado pessoal por construção. Se um dia contiver, o
incidente acima é o plano — e a lição vira item novo na baseline do
projeto (baseline viva).
