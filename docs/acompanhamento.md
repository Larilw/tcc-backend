# Acompanhamento do projeto

Lista única do que foi feito, do que está em andamento e do que aguarda aprovação. Atualize este arquivo sempre que o status de um item mudar.

Última atualização: 26/12/2026

## Legenda de status

| Status | Significado | Próximo passo |
|---|---|---|
| ⬜ Sem spec | Requisito ainda sem especificação | Escrever a spec |
| 📝 Rascunho | Spec escrita, **aguardando aprovação** | Revisar e aprovar a spec |
| ✅ Aprovada | Spec aprovada, pronta para implementar | Iniciar o desenvolvimento |
| 🚧 Em desenvolvimento | Implementação em andamento | Concluir os critérios de pronto |
| ✔️ Concluída | Todos os critérios de pronto marcados | — |
| ⛔ Bloqueada | Parada por pendência (descrita em Observações) | Resolver a pendência |

## Resumo

| Status | Quantidade |
|---|---|
| ⬜ Sem spec | 0 |
| 📝 Rascunho | 17 |
| ✅ Aprovada | 0 |
| 🚧 Em desenvolvimento | 0 |
| ✔️ Concluída | 1 |
| ⛔ Bloqueada | 0 |

## Requisitos funcionais

Requisitos de `docs/requisitos/requisitos.md`; specs em `docs/especificacoes/`. As specs são escritas na branch `docs/especificacoes`; a implementação de cada RF usa a sua branch `feat/RF-XX-nome-curto`.

Ordem de implementação sugerida pelas dependências das specs: RF-01, RF-02, RF-03, RF-04, RF-05, RF-08, RF-07, RF-06, RF-09, RF-10, RF-11, RF-12, RF-13, RF-14, RF-15, RF-16, RF-17, RF-18.

| ID | Requisito | Status | Spec | Branch | PR | Observações |
|---|---|---|---|---|---|---|
| RF-01 | Login | ✔️ Concluída | [RF-01-login.md](especificacoes/RF-01-login.md) | `feat/RF-01-login` | [#8](https://github.com/Larilw/tcc-backend/pull/8) | Sem pendências (D-39 a D-42) |
| RF-02 | Renovar sessão | 📝 Rascunho | [RF-02-renovar-sessao.md](especificacoes/RF-02-renovar-sessao.md) | `docs/especificacoes` | — | Pendências na seção 10 da spec |
| RF-03 | Logout | 📝 Rascunho | [RF-03-logout.md](especificacoes/RF-03-logout.md) | `docs/especificacoes` | — | Pendências na seção 10 da spec |
| RF-04 | Criar o primeiro Admin | 📝 Rascunho | [RF-04-criar-admin.md](especificacoes/RF-04-criar-admin.md) | `docs/especificacoes` | — | Pendências na seção 10 da spec |
| RF-05 | Manter usuários | 📝 Rascunho | [RF-05-usuarios.md](especificacoes/RF-05-usuarios.md) | `docs/especificacoes` | — | Pendências na seção 10 da spec |
| RF-06 | Vincular gestor a UVRs | 📝 Rascunho | [RF-06-vinculos-gestor.md](especificacoes/RF-06-vinculos-gestor.md) | `docs/especificacoes` | — | Pendências na seção 10 da spec |
| RF-07 | Manter UVRs | 📝 Rascunho | [RF-07-uvrs.md](especificacoes/RF-07-uvrs.md) | `docs/especificacoes` | — | Pendências na seção 10 da spec |
| RF-08 | Consultar estados e cidades | 📝 Rascunho | [RF-08-estados-cidades.md](especificacoes/RF-08-estados-cidades.md) | `docs/especificacoes` | — | Pendências na seção 10 da spec |
| RF-09 | Cadastrar dispositivo | 📝 Rascunho | [RF-09-cadastrar-dispositivo.md](especificacoes/RF-09-cadastrar-dispositivo.md) | `docs/especificacoes` | — | Pendências na seção 10 da spec |
| RF-10 | Regenerar token do dispositivo | 📝 Rascunho | [RF-10-regenerar-token.md](especificacoes/RF-10-regenerar-token.md) | `docs/especificacoes` | — | Pendências na seção 10 da spec |
| RF-11 | Manter dispositivos | 📝 Rascunho | [RF-11-dispositivos.md](especificacoes/RF-11-dispositivos.md) | `docs/especificacoes` | — | Pendências na seção 10 da spec |
| RF-12 | Monitorar dispositivos | 📝 Rascunho | [RF-12-monitorar-dispositivos.md](especificacoes/RF-12-monitorar-dispositivos.md) | `docs/especificacoes` | — | Pendências na seção 10 da spec |
| RF-13 | Receber lote | 📝 Rascunho | [RF-13-receber-lote.md](especificacoes/RF-13-receber-lote.md) | `docs/especificacoes` | — | Pendências na seção 10 da spec |
| RF-14 | Relatório de totais | 📝 Rascunho | [RF-14-relatorio-totais.md](especificacoes/RF-14-relatorio-totais.md) | `docs/especificacoes` | — | Pendências na seção 10 da spec |
| RF-15 | Lista de coletas | 📝 Rascunho | [RF-15-lista-coletas.md](especificacoes/RF-15-lista-coletas.md) | `docs/especificacoes` | — | Pendências na seção 10 da spec |
| RF-16 | Exportar coletas em CSV | 📝 Rascunho | [RF-16-exportar-csv.md](especificacoes/RF-16-exportar-csv.md) | `docs/especificacoes` | — | Pendências na seção 10 da spec |
| RF-17 | Mapa de calor | 📝 Rascunho | [RF-17-mapa-calor.md](especificacoes/RF-17-mapa-calor.md) | `docs/especificacoes` | — | Pendências na seção 10 da spec |
| RF-18 | Rotas | 📝 Rascunho | [RF-18-rotas.md](especificacoes/RF-18-rotas.md) | `docs/especificacoes` | — | Pendências na seção 10 da spec |

## Pendências gerais

Decisões e ações fora dos RFs que bloqueiam ou afetam o desenvolvimento.

- [ ] Revisar as 18 specs e responder às pendências da seção 10 de cada uma, para aprová-las. RF-01 revisada em 26/12/2026 (D-39 a D-42); faltam 17.
- [x] Decidir as lacunas de contrato e comportamento das specs: registradas em `requisitos.md` (RN-17 a RN-22 e decisões D-01 a D-38), com o modelo ER atualizado e o `email-validator` aprovado. Concluída em 26/12/2026.

- [x] Completar a estrutura base do projeto (branch `chore/setup-projeto`): configuração por variáveis de ambiente com `.env.example`, CORS configurável, prefixo `/api/v1`, sessão assíncrona com o PostGIS, Alembic com a migração 0001 (extensão PostGIS), banco PostGIS separado para testes (`tcc_test`, via `TEST_DATABASE_URL`), Dockerfile e `docker-compose` (RNF-02 a RNF-05, RNF-09). Concluída em 26/12/2026.
- [x] Ativar o CI: `.github/workflows/ci.yml` roda Ruff (lint e formatação) e pytest com cobertura ≥ 80% em todo PR e push na `main`; passo provisório removido em 26/12/2026.
- [x] No GitHub: ativar "Allow auto-merge" e deixar só "Allow squash merging" (merge commit e rebase merging desligados; título do squash = título do PR). Aplicado em 26/12/2026.
- [x] No GitHub: proteger a `main` (ruleset "Proteção da main": PR obrigatório sem aprovação, só squash, verificação "Lint e testes" obrigatória com branch atualizada, sem force push nem exclusão, sem bypass). Criado em 26/12/2026.
- [x] Instalar e autenticar o GitHub CLI (`gh`), usado para abrir o PR com auto-merge (gh 2.108.0, conta Larilw, protocolo SSH).
- [x] Aprovar as dependências propostas: pydantic-settings, pyjwt e argon2-cffi (`requisitos.md`, seção 9). Aprovadas em 26/12/2026.
- [x] Instalar o Python na máquina de desenvolvimento (RNF-01): Python 3.15.3; projeto migrado de 3.12 para 3.15 em 26/12/2026.
- [x] Instalar e iniciar o Docker (RNF-05, RNF-14): Docker 29.10.2 e Compose v5.8.1; PostGIS 16-3.4 testado em container com conexão assíncrona do Python 3.15 em 26/12/2026.

## Decisões a validar

Decisões tomadas durante a implementação, sem consulta. ⬜ = aguardando validação.

| RF | Decisão | Motivo | Alternativa descartada | Onde | Validada |
|---|---|---|---|---|---|
| RF-01 | O 401 das rotas protegidas leva o cabeçalho `WWW-Authenticate: Bearer`; o corpo é o da spec | O padrão HTTP pede o cabeçalho no 401 | Responder só o corpo | `app/auth/dependencies.py` | ⬜ |
| RF-01 | Logins simultâneos do mesmo e-mail são atendidos um por vez (trava no Postgres) | Sem isso, tentativas em paralelo passam do limite de 5 falhas (RN-17) | Aceitar a folga sob concorrência | `app/auth/service.py` | ⬜ |
| RF-01 | E-mail sem conta também passa pela conferência de um hash | O tempo de resposta não revela quais contas existem (RN-17) | Responder 401 direto, mais rápido | `app/auth/service.py` | ⬜ |
| RF-01 | Limites exatos: 5 falhas em menos de 15 min bloqueiam; aos 15 min da última, libera | A spec não diz o que vale no instante exato | Incluir o instante exato na janela, o que permitiria novo bloqueio com 1 falha logo após a liberação | `app/auth/lockout.py` | ⬜ |
| RF-01 | `JWT_SECRET` vazia impede a API de subir; não há tamanho mínimo | A spec só diz que é obrigatória | Exigir 32 caracteres ou mais | `app/config.py` | ⬜ |

## Concluído

| Data | Item | Commit |
|---|---|---|
| 26/12/2026 | Estrutura `docs/`, diagramas e CLAUDE.md | `ad45b15` |
| 26/12/2026 | Documento de requisitos e modelo ER atualizado | `a37780e` |
| 26/12/2026 | Modelo de especificação, acompanhamento e padrão de branches | `7479201` |
| 26/12/2026 | Workflow de CI pré-configurado (PR #1) | `c438ca4` |
| 26/12/2026 | Projeto migrado para Python 3.15 (PR #2) | `dfcc70c` |
| 26/12/2026 | Regras de perguntas e proteção da main (PR #3) | `24d7eb2` |
| 26/12/2026 | CI ativado com dependências, Ruff e pytest (PR #4) | `6c281fd` |
| 26/12/2026 | Estrutura base do projeto (PR #5) | `0593201` |
| 26/12/2026 | Specs dos 18 RFs em rascunho (PR #6) | `97e6b6e` |
| 26/12/2026 | Decisões D-39 a D-42 da spec RF-01 (PR #7) | `731a12f` |
| 26/12/2026 | RF-01 Login (PR #8) | `f6cc9d4` |
