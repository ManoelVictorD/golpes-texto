# Privacidade — golpes-texto — Os padrões linguísticos das mensagens de golpe brasileiras

- **Telemetria de terceiros: nenhuma.** Sem analytics, pixel ou fonte
  externa rastreável na demonstração.
- **Dado local fica local.** O que a interface guarda no navegador
  (localStorage/IndexedDB, quando usa) serve só ao funcionamento no
  próprio dispositivo, com expiração e caminho de apagar/exportar na
  própria interface quando há dado do usuário.
- **Minimização:** só o campo necessário à tarefa; nada de CPF, senha
  ou dado sensível em log, URL ou armazenamento em claro.
- **Base legal e finalidade:** execução da tarefa pedida pelo usuário;
  nenhum compartilhamento com terceiros além do serviço que o próprio
  usuário configurar explicitamente.
- **Direitos:** apagar os dados locais do navegador encerra o
  tratamento local; dúvidas pelo canal do SECURITY.md.

## Programa de governança em privacidade (LGPD, art. 50), 2026-12-27

O fluxo real recebe mensagens de golpe contribuídas, detecta PII de forma conservadora e rejeita a linha inteira quando encontra CPF, telefone, e-mail, CNPJ, cartão, placa, CEP, nome suspeito ou URL de marca real; o dataset publicado só carrega texto anonimizado e padrões linguísticos agregados. Regras do programa: falso positivo custa revisão humana e falso negativo custa vazamento, então a detecção é fail-closed, a anonimização redige tudo que a detecção acha e nenhum texto bruto entra no repositório. Risco avaliado é reidentificação por combinação de trechos; salvaguardas são rejeição em vez de conserto da linha commitada, schema que reprova PII e testes adversariais de injeção. Incidente: se PII aparecer no dataset, remover a linha, republicar, avaliar comunicação pelo art. 48 e registrar no `SECURITY.md`. Efetividade demonstrável: suíte de anonimização e schema no CI a cada mudança e revisão do programa a cada rotação.
