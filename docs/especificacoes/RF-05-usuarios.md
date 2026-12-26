# RF-05 — Manter usuários

| Campo | Valor |
|---|---|
| Status | Rascunho |
| Requisito | RF-05 |
| Regras de negócio | RN-02, RN-03, RN-04, RN-18, RN-20 |
| Requisitos não funcionais | RNF-07, RNF-13 |
| Depende de | RF-01 |
| Branch | `feat/RF-05-usuarios` |
| PR | — |

## 1. Objetivo

Permitir que o Admin crie, liste, consulte, edite, desative e reative usuários `admin` e `manager`. Desativar revoga as sessões do usuário (RN-04) e nunca apaga o registro (RN-03).

## 2. Escopo

**Inclui:**
- Criar, listar (paginado), consultar e editar usuários.
- Redefinir a senha de um usuário pela edição (D-15).
- Desativar e reativar (D-06), com as travas do último Admin (RN-20).

**Não inclui:**
- Vínculos gestor–UVR (RF-06); a criação não recebe UVRs (D-16).
- Trocar o papel: não existe (RN-18).
- Criar o primeiro Admin (RF-04).

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Admin | Tudo neste RF (RN-02) | — |
| Gestor | Nada | 403 (D-05) |
| Dispositivo | Nada | 401 |

## 4. Contrato da API

Todos os endpoints: **autenticação** por access token de Admin; 401 sem token válido e 403 para Gestor (D-05). Usuário na resposta:

```json
{ "id": 7, "name": "Ana", "email": "ana@exemplo.com", "role": "manager", "active": true, "created_at": "2026-12-26T13:00:00Z" }
```

### `POST /api/v1/users`

- **Corpo:**

```json
{ "name": "Ana", "email": "ana@exemplo.com", "password": "segredo123", "role": "manager" }
```

- **Sucesso:** `201` com o usuário.
- **Erros:** 409 e-mail já cadastrado (D-05) `{"detail": "E-mail já cadastrado"}`; 422 validação (nome vazio ou acima de 120 caracteres, e-mail inválido, senha com menos de 8, papel fora de `admin`/`manager`).

### `GET /api/v1/users`

| Nome | Tipo | Obrigatório | Regras |
|---|---|---|---|
| page | inteiro | não | ≥ 1, padrão 1 (RNF-13) |
| page_size | inteiro | não | 1 a 500, padrão 50 (RNF-13) |
| active | booleano | não | filtra por situação (D-07) |
| role | `admin` \| `manager` | não | filtra por papel (D-07) |

- **Sucesso:** `200`, ordenado por nome (D-07):

```json
{ "items": [ { "id": 7, "name": "Ana", "...": "..." } ], "total": 1, "page": 1, "page_size": 50 }
```

- **Erros:** 422 parâmetro inválido.

### `GET /api/v1/users/{id}`

- **Sucesso:** `200` com o usuário. **Erros:** 404 inexistente `{"detail": "Usuário não encontrado"}`.

### `PATCH /api/v1/users/{id}`

- **Corpo** (todos opcionais; `role` não é aceito, RN-18):

```json
{ "name": "Ana Souza", "email": "ana.souza@exemplo.com", "password": "novasenha123" }
```

- **Sucesso:** `200` com o usuário.
- **Erros:** 404 inexistente; 409 e-mail já usado por outro usuário; 422 validação, incluindo corpo com `role` ou campo desconhecido.

### `POST /api/v1/users/{id}/deactivate` e `POST /api/v1/users/{id}/activate`

- **Sucesso:** `200` com o usuário. Repetir a operação sobre quem já está no estado pedido também dá 200 (sem efeito).
- **Erros:** 404 inexistente; 409 ao desativar a si mesmo `{"detail": "Não é possível desativar o próprio usuário"}` ou o último Admin ativo `{"detail": "Não é possível desativar o último Admin ativo"}` (RN-20).

## 5. Regras e comportamento

1. E-mail normalizado em minúsculas e validado (D-09); único entre todos os usuários, ativos e inativos (RF-05).
2. Senha com no mínimo 8 caracteres, gravada em hash Argon2id (RNF-07).
3. O papel é definido na criação e não muda (RN-18).
4. Editar a senha revoga todos os refresh tokens do usuário editado (D-15).
5. Desativar: `active = false` e revogação de todos os refresh tokens do usuário (RN-03, RN-04). O access token dele passa a ser recusado na hora (D-12, RF-01).
6. Não pode desativar a si mesmo nem o último Admin ativo (RN-20).
7. Reativar: `active = true`. Os vínculos de UVR, se houver, continuam como estavam (RN-03).
8. Não há exclusão física (RN-03).

## 6. Dados

- **Tabelas lidas:** `app_user`.
- **Tabelas gravadas:** `app_user`, `refresh_token`.
- **Migração necessária:** não.
- **Índices:** `app_user.email` único (RF-01); índice em `app_user.name` para a ordenação.

## 7. Critérios de pronto

- [ ] CA-01 — Dado um Admin, quando cria um usuário válido, então recebe 201 e a senha fica só como hash.
- [ ] CA-02 — Dado um e-mail já cadastrado (com qualquer combinação de maiúsculas), quando cria ou edita com ele, então recebe 409.
- [ ] CA-03 — Dado vários usuários, quando lista, então recebe a página certa, ordenada por nome, com `total`, e os filtros `active` e `role` funcionam.
- [ ] CA-04 — Dado um usuário, quando o Admin muda a senha dele, então a senha nova funciona no login e os refresh tokens dele ficam revogados (D-15).
- [ ] CA-05 — Dado uma edição com `role`, então recebe 422 e o papel não muda (RN-18).
- [ ] CA-06 — Dado um usuário ativo, quando é desativado, então não entra mais, os refresh tokens dele ficam revogados e o access token dele é recusado (RN-04, D-12).
- [ ] CA-07 — Dado o Admin, quando tenta desativar a si mesmo ou o último Admin ativo, então recebe 409 (RN-20).
- [ ] CA-08 — Dado um usuário inativo, quando é reativado, então volta a entrar.
- [ ] CA-09 — Dado um Gestor, quando chama qualquer endpoint deste RF, então recebe 403; sem token, 401.
- [ ] CA-10 — Dado um id inexistente, quando consulta, edita, desativa ou reativa, então recebe 404.
- [ ] Todos os testes da seção 8 passam.
- [ ] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [ ] Endpoints aparecem corretos na documentação OpenAPI, na tag "Usuários", com o esquema Bearer e os erros documentados (D-33).

## 8. Testes

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | API | Criar usuário válido | 201; hash Argon2id; e-mail em minúsculas | CA-01 |
| T-02 | API | Criar com dados inválidos (cada campo) | 422 | seção 4 |
| T-03 | API | Criar e editar com e-mail repetido | 409 | CA-02 |
| T-04 | API | Listar com paginação e filtros | ordem por nome; `total` certo; filtros aplicados | CA-03 |
| T-05 | API | Consultar por id | 200; 404 se inexistente | CA-10 |
| T-06 | API | Editar nome e e-mail | 200 com os dados novos | seção 4 |
| T-07 | API | Editar senha | login com a nova; refresh antigo revogado | CA-04 |
| T-08 | API | Editar com `role` | 422; papel igual | CA-05 |
| T-09 | API | Desativar usuário | login 401; refresh revogado; `/auth/me` com o access antigo 401 | CA-06 |
| T-10 | API | Desativar a si mesmo; desativar o último Admin ativo | 409 | CA-07 |
| T-11 | API | Reativar | login volta a funcionar | CA-08 |
| T-12 | API | Gestor em cada endpoint; chamada sem token | 403; 401 | CA-09 |
| T-13 | API | Operações com id inexistente | 404 | CA-10 |
| T-14 | API | OpenAPI | tag, Bearer e erros documentados | D-33 |

## 9. Dependências técnicas

- Nenhuma dependência nova.

## 10. Pendências

- Confirmar os caminhos, os campos (incluindo `items`, `total`, `page`, `page_size` da paginação) e as mensagens propostos, que seguem D-01, D-02, D-05 e RNF-13 mas não têm fonte própria.
