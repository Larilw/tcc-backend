# RF-01 — Login

| Campo | Valor |
|---|---|
| Status | Concluída |
| Requisito | RF-01 |
| Regras de negócio | RN-04, RN-05, RN-17 |
| Requisitos não funcionais | RNF-02, RNF-04, RNF-06, RNF-07, RNF-09 |
| Depende de | Nenhum |
| Branch | `feat/RF-01-login` |
| PR | [#8](https://github.com/Larilw/tcc-backend/pull/8) |

## 1. Objetivo

Permitir que Admin e Gestor entrem na plataforma com e-mail e senha e recebam um access token (JWT) e um refresh token. Também entrega o bloqueio de login por tentativas, a consulta do usuário atual (`GET /auth/me`) e a dependência de autenticação que as rotas protegidas dos outros RFs vão usar.

## 2. Escopo

**Inclui:**
- `POST /api/v1/auth/login` com bloqueio por tentativas (RN-17).
- `GET /api/v1/auth/me`, com id, nome, e-mail e papel (D-14).
- Dependência de autenticação: valida o access token, lê o usuário no banco e recusa o inativo (D-12).
- Dependência que exige o papel `admin`, para os RFs de cadastro.
- Migração que cria `app_user`, `refresh_token` e `login_attempt`.
- Hash de senha com Argon2id (RNF-07) e geração e hash de tokens opacos (D-13).

**Não inclui:**
- Renovar sessão (RF-02) e logout (RF-03).
- Criar usuários (RF-04 e RF-05).
- Campo `recycling_units` no `GET /auth/me`: entra no RF-06, que cria os vínculos.

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Admin | Fazer login e consultar `/auth/me` | — |
| Gestor | Fazer login e consultar `/auth/me` | — |
| Dispositivo | Nada neste RF | 401 em `/auth/me` (token de dispositivo não é access token) |

## 4. Contrato da API

### `POST /api/v1/auth/login`

- **Autenticação:** nenhuma
- **Parâmetros de caminho e de consulta:** nenhum.
- **Corpo da requisição (D-08):**

```json
{ "email": "ana@exemplo.com", "password": "segredo123" }
```

- **Resposta de sucesso:** `200`

```json
{ "access_token": "<jwt>", "refresh_token": "<token opaco>", "token_type": "bearer" }
```

- **Erros:**

| Código HTTP | Quando | Corpo |
|---|---|---|
| 401 | E-mail inexistente, senha errada ou usuário inativo (D-08, RN-04) | `{"detail": "E-mail ou senha inválidos"}` |
| 422 | Corpo fora do formato (campo ausente, e-mail inválido) | validação padrão do FastAPI (D-40) |
| 429 | E-mail bloqueado por tentativas (RN-17) | `{"detail": "Muitas tentativas, tente mais tarde"}` (D-39) |

### `GET /api/v1/auth/me`

- **Autenticação:** access token do usuário
- **Parâmetros:** nenhum.
- **Resposta de sucesso:** `200`

```json
{ "id": 1, "name": "Ana", "email": "ana@exemplo.com", "role": "manager" }
```

- **Erros:**

| Código HTTP | Quando | Corpo |
|---|---|---|
| 401 | Token ausente, inválido, expirado, de usuário inexistente ou inativo (D-12) | `{"detail": "Não autenticado"}` (D-39) |

## 5. Regras e comportamento

**Login**
1. O e-mail é normalizado em minúsculas antes de qualquer consulta (D-09).
2. Se o e-mail está bloqueado (passo 6), responde 429 sem conferir a senha.
3. Busca o usuário pelo e-mail. Se não existir, a senha não conferir com o hash Argon2id ou o usuário estiver inativo, registra uma falha em `login_attempt` e responde 401 com a mensagem genérica (D-08, RN-04, RN-17).
4. Com sucesso: apaga as falhas daquele e-mail (RN-17), gera o access token e o refresh token e grava o refresh token como hash SHA-256 em `refresh_token`, com `expires_at` = agora + validade configurada (RNF-06, D-13).
5. O access token é um JWT HS256 assinado com `JWT_SECRET`, com `sub` = id do usuário, `role` = papel e `exp` = agora + validade configurada (RNF-06, D-12, RN-05).
6. **Bloqueio (RN-17):** o e-mail está bloqueado quando há `LOGIN_MAX_FAILURES` falhas dentro de `LOGIN_WINDOW_MINUTES` e a última dessas falhas tem menos de `LOGIN_LOCK_MINUTES`. Tentativa feita durante o bloqueio não conta como falha, e o bloqueio não se estende (D-34). A cada login, as falhas daquele e-mail mais antigas que janela + bloqueio são apagadas.

**Usuário atual e dependência de autenticação**
7. Lê o cabeçalho `Authorization: Bearer <jwt>`; valida assinatura e `exp`.
8. Lê o usuário pelo `sub` no banco a cada requisição. Inexistente ou inativo: 401 (D-12).
9. A dependência de Admin responde 403 `{"detail": "Acesso negado"}` quando o papel não é `admin` (D-05, D-39).

## 6. Dados

- **Tabelas lidas:** `app_user`, `login_attempt`.
- **Tabelas gravadas:** `refresh_token`, `login_attempt`.
- **Migração necessária:** sim. Cria `app_user` (com o tipo enumerado `role`), `refresh_token` e `login_attempt`, como no modelo ER.
- **Índices:** `app_user.email` único; `refresh_token.token_hash` único; índice em `refresh_token.app_user_id` (D-41); índice em `login_attempt (email, attempted_at)`.

## 7. Critérios de pronto

- [x] CA-01 — Dado um usuário ativo, quando faz login com e-mail e senha certos, então recebe 200 com access token e refresh token, e o refresh fica gravado só como hash.
- [x] CA-02 — Dado e-mail com maiúsculas diferentes das gravadas, quando faz login com a senha certa, então entra (D-09).
- [x] CA-03 — Dado e-mail inexistente, senha errada ou usuário inativo, quando faz login, então recebe 401 com a mesma mensagem nos três casos (D-08, RN-04).
- [x] CA-04 — Dado 5 falhas em 15 minutos para um e-mail, quando tenta de novo, mesmo com a senha certa, então recebe 429; passados 15 minutos da última falha, consegue entrar, mesmo que tenha tentado durante o bloqueio (RN-17, D-34).
- [x] CA-05 — Dado falhas anteriores, quando faz login com sucesso, então as falhas daquele e-mail são zeradas (RN-17).
- [x] CA-06 — Dado e-mail inexistente, quando erra 5 vezes, então também recebe 429 (RN-17).
- [x] CA-07 — Dado access token válido, quando chama `/auth/me`, então recebe id, nome, e-mail e papel.
- [x] CA-08 — Dado access token de usuário desativado depois da emissão, quando chama `/auth/me`, então recebe 401 (D-12).
- [x] CA-09 — Dado token ausente, malformado, com assinatura errada ou expirado, quando chama `/auth/me`, então recebe 401.
- [x] CA-10 — Dado um Gestor, quando acessa uma rota protegida pela dependência de Admin, então recebe 403.
- [x] Todos os testes da seção 8 passam.
- [x] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [x] Endpoints aparecem corretos na documentação OpenAPI, na tag "Autenticação", com o esquema Bearer em `/auth/me` e os erros documentados (D-33).

## 8. Testes

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | unidade | Hash e verificação de senha | Argon2id; senha certa confere, errada não | CA-01, RNF-07 |
| T-02 | unidade | Geração de token opaco e hash | 32 bytes url-safe; hash SHA-256 determinístico | CA-01, D-13 |
| T-03 | unidade | Emissão e leitura do JWT | `sub`, `role` e `exp` corretos; assinatura errada e expirado recusados | CA-09, D-12 |
| T-04 | unidade | Regra de bloqueio com falhas em horários dados | bloqueia com 5 em 15 min; libera 15 min após a última | CA-04, RN-17 |
| T-05 | integração | Migração cria as três tabelas | tabelas e índices existem | seção 6 |
| T-06 | API | Login com credenciais certas | 200, tokens, hash gravado em `refresh_token` | CA-01 |
| T-07 | API | Login com e-mail em maiúsculas | 200 | CA-02 |
| T-08 | API | Login com e-mail inexistente, senha errada e usuário inativo | 401 com mensagem idêntica | CA-03 |
| T-09 | API | 5 falhas, tentativa durante o bloqueio e nova tentativa com senha certa | 429; tentativa no bloqueio não registrada; após 15 min da 5ª falha (relógio controlado), 200 | CA-04, D-34 |
| T-10 | API | Falhas seguidas de sucesso | `login_attempt` sem falhas daquele e-mail | CA-05 |
| T-11 | API | 5 falhas com e-mail inexistente | 429 | CA-06 |
| T-12 | API | Corpo inválido | 422 | seção 4 |
| T-13 | API | `/auth/me` com token válido | 200 com os campos | CA-07 |
| T-14 | API | `/auth/me` após desativar o usuário no banco | 401 | CA-08 |
| T-15 | API | `/auth/me` sem token, malformado, assinatura errada, expirado | 401 | CA-09 |
| T-16 | API | Gestor numa rota de teste protegida pela dependência de Admin | 403 | CA-10 |
| T-17 | API | OpenAPI | tag, esquema Bearer e respostas 401/422/429 documentadas | D-33 |

## 9. Dependências técnicas

- Já no projeto: `pyjwt`, `argon2-cffi`, `email-validator` (D-09), SQLAlchemy, Alembic.
- Variáveis de ambiente novas (RNF-09): `JWT_SECRET` (obrigatória), `ACCESS_TOKEN_MINUTES` (padrão 15), `REFRESH_TOKEN_DAYS` (padrão 7), `LOGIN_MAX_FAILURES` (padrão 5), `LOGIN_WINDOW_MINUTES` (padrão 15), `LOGIN_LOCK_MINUTES` (padrão 15). Entram no `.env.example` e no CI. O `docker-compose` lê `JWT_SECRET` do `.env` (D-42).
- O relógio deve ser injetável nos testes, para controlar expiração e bloqueio.

## 10. Pendências

Nenhuma (resolvidas em D-39 a D-42).
