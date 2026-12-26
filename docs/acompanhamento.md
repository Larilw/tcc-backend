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
| ⬜ Sem spec | 18 |
| 📝 Rascunho | 0 |
| ✅ Aprovada | 0 |
| 🚧 Em desenvolvimento | 0 |
| ✔️ Concluída | 0 |
| ⛔ Bloqueada | 0 |

## Requisitos funcionais

Requisitos de `docs/requisitos/requisitos.md`; specs em `docs/especificacoes/`.

| ID | Requisito | Status | Spec | Branch | PR | Observações |
|---|---|---|---|---|---|---|
| RF-01 | Login | ⬜ Sem spec | — | — | — | |
| RF-02 | Renovar sessão | ⬜ Sem spec | — | — | — | |
| RF-03 | Logout | ⬜ Sem spec | — | — | — | |
| RF-04 | Criar o primeiro Admin | ⬜ Sem spec | — | — | — | |
| RF-05 | Manter usuários | ⬜ Sem spec | — | — | — | |
| RF-06 | Vincular gestor a UVRs | ⬜ Sem spec | — | — | — | |
| RF-07 | Manter UVRs | ⬜ Sem spec | — | — | — | |
| RF-08 | Consultar estados e cidades | ⬜ Sem spec | — | — | — | |
| RF-09 | Cadastrar dispositivo | ⬜ Sem spec | — | — | — | |
| RF-10 | Regenerar token do dispositivo | ⬜ Sem spec | — | — | — | |
| RF-11 | Manter dispositivos | ⬜ Sem spec | — | — | — | |
| RF-12 | Monitorar dispositivos | ⬜ Sem spec | — | — | — | |
| RF-13 | Receber lote | ⬜ Sem spec | — | — | — | |
| RF-14 | Relatório de totais | ⬜ Sem spec | — | — | — | |
| RF-15 | Lista de coletas | ⬜ Sem spec | — | — | — | |
| RF-16 | Exportar coletas em CSV | ⬜ Sem spec | — | — | — | |
| RF-17 | Mapa de calor | ⬜ Sem spec | — | — | — | |
| RF-18 | Rotas | ⬜ Sem spec | — | — | — | |

## Pendências gerais

Decisões e ações fora dos RFs que bloqueiam ou afetam o desenvolvimento.

- [x] Completar a estrutura base do projeto (branch `chore/setup-projeto`): configuração por variáveis de ambiente com `.env.example`, CORS configurável, prefixo `/api/v1`, sessão assíncrona com o PostGIS, Alembic com a migração 0001 (extensão PostGIS), banco PostGIS separado para testes (`tcc_test`, via `TEST_DATABASE_URL`), Dockerfile e `docker-compose` (RNF-02 a RNF-05, RNF-09). Concluída em 26/12/2026.
- [x] Ativar o CI: `.github/workflows/ci.yml` roda Ruff (lint e formatação) e pytest com cobertura ≥ 80% em todo PR e push na `main`; passo provisório removido em 26/12/2026.
- [x] No GitHub: ativar "Allow auto-merge" e deixar só "Allow squash merging" (merge commit e rebase merging desligados; título do squash = título do PR). Aplicado em 26/12/2026.
- [x] No GitHub: proteger a `main` (ruleset "Proteção da main": PR obrigatório sem aprovação, só squash, verificação "Lint e testes" obrigatória com branch atualizada, sem force push nem exclusão, sem bypass). Criado em 26/12/2026.
- [x] Instalar e autenticar o GitHub CLI (`gh`), usado para abrir o PR com auto-merge (gh 2.108.0, conta Larilw, protocolo SSH).
- [x] Aprovar as dependências propostas: pydantic-settings, pyjwt e argon2-cffi (`requisitos.md`, seção 9). Aprovadas em 26/12/2026.
- [x] Instalar o Python na máquina de desenvolvimento (RNF-01): Python 3.15.3; projeto migrado de 3.12 para 3.15 em 26/12/2026.
- [x] Instalar e iniciar o Docker (RNF-05, RNF-14): Docker 29.10.2 e Compose v5.8.1; PostGIS 16-3.4 testado em container com conexão assíncrona do Python 3.15 em 26/12/2026.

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
