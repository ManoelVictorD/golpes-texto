# SLO e recuperação — golpes-texto — Os padrões linguísticos das mensagens de golpe brasileiras

- **Objetivo:** demonstração/serviço disponível e íntegro; orçamento
  de erro mensal de 1% das verificações de uptime (quando há uptime).
- **Detecção:** workflow de uptime/console do CI; falha abre alerta e
  só fecha com recuperação verificada, nunca por silêncio.
- **Recuperação:** rollback pela release anterior (docs/ROLLBACK.md);
  dado local do usuário não é tocado pela recuperação.
- **Revisão:** SLO e orçamento revistos a cada rotação de especialistas.

## Limitação adaptativa no cliente (ESP-10, A183), 2026-12-27

Decisão registrada: não há cliente de serviço com cota. A análise de frequência, padrões por tipo de golpe e evolução temporal roda offline, de forma reproduzível, sobre o dataset versionado; nenhum provedor externo é chamado para analisar, anonimizar ou gerar o painel. Sem chamada, não há tentado nem aceito para contar, e inventar contador seria prova falsa. Se um dia entrar coleta ou modelo externo com cota, a limitação adaptativa com janela declarada e recusa local entra antes, junto da avaliação de privacidade.

## Alerta que chama uma pessoa (ESP-20), 2026-12-28

Curador do dataset so e chamado quando a contribuicao ameaca a
seguranca de quem relatou o golpe: linha com dado pessoal que a
anonimizacao nao removeu, rejeicao fail-closed repetida do mesmo lote
ou painel gerado divergindo do dataset versionado. Mensagem comum
classificada e estatistica recalculada igual nao interrompem
ninguem. O chamado aponta o lote e o tipo de dado que vazou sem
repetir o dado no aviso, porque a acao e barrar a publicacao e
revisar a linha antes de qualquer exportacao.
