# Política de Segurança — golpes-texto

## Como reportar uma vulnerabilidade

Envie um e-mail para **victorduarterabelo@gmail.com** com o assunto
`[golpes-texto] Vulnerabilidade — <resumo>`. Descreva o problema, os passos
para reproduzir e, se souber, o impacto. **Não abra issue pública** com
detalhes da vulnerabilidade antes de ela ser corrigida.

- **Prazo de resposta:** até 5 dias úteis para confirmar o recebimento.
- **Prazo de correção:** vulnerabilidade crítica em até 24h; alta em até 7 dias.
- **Divulgação:** após a correção, com crédito a quem reportou (se quiser).

## O que este projeto faz com dados

- **Nenhum dado pessoal real.** O dataset contém apenas reconstruções de
  padrões de golpe denunciados publicamente, com marcadores
  (`[NOME]`, `[CPF]`, `[TELEFONE]`) e domínios ficcionalizados. Ver
  `DATA-CARD.md`.
- **Nenhum dado de usuário é coletado.** O dashboard é estático, não tem
  backend, não usa cookies, não chama nenhuma API e não envia nada para
  servidor algum. Os filtros rodam 100% no navegador do visitante.
- **Nenhum segredo.** Não há chaves, tokens ou credenciais no código, no
  histórico ou no CI. O runtime é Python stdlib apenas.

## Controles aplicados

- Gitleaks no CI com histórico completo (bloqueante).
- Auditoria de dependências (`pip-audit`, bloqueante) — runtime sem
  dependências; dev com versões fixas.
- CodeQL `security-extended` com envio de SARIF.
- Dependency review em PRs; Dependabot alerts + security updates;
  secret scanning + push protection.
- Actions fixadas por SHA + `actions.lock` verificado no CI.
- Branch protection no `main` exigindo os status checks do CI (sem
  exigir PR; `enforce_admins=false`).
- CSP restritiva no dashboard, sem recurso externo, dados inseridos com
  `textContent`, frame-buster em arquivo externo, console silencioso
  verificado por leitura real (Chromium headless).

Ver `THREAT-MODEL.md` (ameaças e controles por ativo) e
`INCIDENT-RESPONSE.md` (o que fazer se algo for encontrado).
