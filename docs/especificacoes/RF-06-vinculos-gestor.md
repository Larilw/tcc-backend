# RF-06 — Vincular gestor a UVRs

| Campo | Valor |
|---|---|
| Status | Rascunho |
| Requisito | RF-06 |
| Regras de negócio | RN-01, RN-02, RN-06 |
| Requisitos não funcionais | RNF-02 |
| Depende de | RF-05, RF-07 |
| Branch | `feat/RF-06-vinculos-gestor` |
| PR | — |

## 1. Objetivo

Permitir que o Admin defina quais UVRs cada Gestor acompanha (relação N:N). Esses vínculos definem o escopo do Gestor nas consultas (RN-01). O RF também acrescenta as UVRs vinculadas ao `GET /auth/me` (D-14).

## 2. Escopo

**Inclui:**
- `PUT /api/v1/users/{id}/recycling-units`, que substitui a lista inteira (D-16).
- `GET /api/v1/users/{id}/recycling-units`.
- Campo `recycling_units` no `GET /api/v1/auth/me` (D-14).

**Não inclui:**
- Criação da tabela `manager_recycling_unit` e da regra de escopo: ficam no RF-07, que precisa delas para o Gestor ver as próprias UVRs (D-18).
- Vínculo na criação do usuário: não existe (D-16).

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Admin | Ler e substituir os vínculos de qualquer Gestor (RN-02) | — |
| Gestor | Ver as próprias UVRs no `/auth/me` | 403 nos endpoints de vínculo (D-05) |
| Dispositivo | Nada | 401 |

## 4. Contrato da API

UVR resumida nas respostas: `{ "id": 3, "name": "UVR Centro", "active": true }`.

### `PUT /api/v1/users/{id}/recycling-units`

- **Autenticação:** access token de Admin.
- **Corpo** (lista completa; vazia remove todos os vínculos):

```json
{ "recycling_unit_ids": [3, 5] }
```

- **Sucesso:** `200` com a lista resultante, ordenada por nome:

```json
{ "items": [ { "id": 3, "name": "UVR Centro", "active": true } ] }
```

- **Erros:**

| Código HTTP | Quando | Corpo |
|---|---|---|
| 401 | Sem token válido | `{"detail": "Não autenticado"}` |
| 403 | Chamada por Gestor | `{"detail": "Acesso negado"}` |
| 404 | Usuário inexistente, ou id de UVR inexistente na lista | `{"detail": "Usuário não encontrado"}` / `{"detail": "UVR não encontrada: 9"}` |
| 409 | Usuário alvo é Admin (RF-06) ou novo vínculo com UVR inativa (RN-06) | `{"detail": "Só gestores recebem UVRs"}` / `{"detail": "UVR inativa não recebe novos gestores: 5"}` |
| 422 | Corpo fora do formato | validação padrão do FastAPI |

### `GET /api/v1/users/{id}/recycling-units`

- **Autenticação:** access token de Admin.
- **Sucesso:** `200`, mesmo formato do PUT. Admin alvo devolve lista vazia.
- **Erros:** 401, 403 e 404 como acima.

### `GET /api/v1/auth/me` (alteração)

Passa a incluir `"recycling_units": [ { "id": 3, "name": "UVR Centro", "active": true } ]`, ordenado por nome. Para Admin, a lista é vazia (Admin não tem UVR vinculada, seção 3 dos requisitos).

## 5. Regras e comportamento

1. Só usuário `manager` recebe vínculo (RF-06). Gestor inativo pode receber (D-16).
2. Ids repetidos na lista contam uma vez.
3. Para cada UVR da lista que ainda não está vinculada: se estiver inativa, a operação inteira é recusada com 409 (RN-06). UVR inativa que já estava vinculada pode continuar na lista.
4. Validações aprovadas: na mesma transação, apaga os vínculos que saíram e cria os que entraram.
5. O escopo do Gestor nas consultas passa a refletir a nova lista na próxima requisição, porque as UVRs são lidas do banco a cada vez (D-12).

## 6. Dados

- **Tabelas lidas:** `app_user`, `recycling_unit`, `manager_recycling_unit`.
- **Tabelas gravadas:** `manager_recycling_unit`.
- **Migração necessária:** não (tabela criada no RF-07).
- **Índices:** chave primária composta (`app_user_id`, `recycling_unit_id`); índice em `recycling_unit_id`.

## 7. Critérios de pronto

- [ ] CA-01 — Dado um Gestor sem vínculos, quando o Admin envia `[3, 5]`, então o Gestor fica com as duas UVRs.
- [ ] CA-02 — Dado um Gestor com `[3, 5]`, quando o Admin envia `[5, 7]`, então fica com 5 e 7; enviando `[]`, fica sem nenhuma.
- [ ] CA-03 — Dado um alvo Admin, quando o Admin envia uma lista, então recebe 409 (RF-06).
- [ ] CA-04 — Dado uma UVR inativa ainda não vinculada, quando entra na lista, então recebe 409 e nada muda; já vinculada, pode permanecer (RN-06).
- [ ] CA-05 — Dado um Gestor inativo, quando recebe vínculos, então a operação funciona (D-16).
- [ ] CA-06 — Dado id de usuário ou de UVR inexistente, então recebe 404 e nada muda.
- [ ] CA-07 — Dado um Gestor, quando chama os endpoints de vínculo, então recebe 403.
- [ ] CA-08 — Dado um Gestor com vínculos, quando chama `/auth/me`, então vê as UVRs; um Admin vê lista vazia (D-14).
- [ ] CA-09 — Dado um vínculo removido, quando o Gestor consulta as UVRs (RF-07), então a UVR removida não aparece mais (RN-01).
- [ ] Todos os testes da seção 8 passam.
- [ ] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [ ] Endpoints aparecem corretos na documentação OpenAPI, na tag "Usuários", com o esquema Bearer e os erros documentados (D-33).

## 8. Testes

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | API | PUT em Gestor sem vínculos | 200; lista com as UVRs | CA-01 |
| T-02 | API | PUT substituindo e PUT com lista vazia | vínculos refletem a última lista | CA-02 |
| T-03 | API | PUT com ids repetidos | cada UVR uma vez | seção 5 |
| T-04 | API | PUT em Admin | 409 | CA-03 |
| T-05 | API | PUT com UVR inativa nova; com UVR inativa já vinculada | 409 sem mudança; 200 mantendo | CA-04 |
| T-06 | API | PUT em Gestor inativo | 200 | CA-05 |
| T-07 | API | PUT com usuário inexistente; com UVR inexistente | 404; nada muda | CA-06 |
| T-08 | API | Gestor chamando PUT e GET | 403 | CA-07 |
| T-09 | API | GET dos vínculos | 200 ordenado por nome | seção 4 |
| T-10 | API | `/auth/me` de Gestor e de Admin | UVRs do Gestor; lista vazia do Admin | CA-08 |
| T-11 | API | Remover vínculo e listar UVRs como Gestor | UVR removida ausente | CA-09 |
| T-12 | API | OpenAPI | rotas e erros documentados | D-33 |

## 9. Dependências técnicas

- Nenhuma dependência nova.

## 10. Pendências

- Confirmar os caminhos, os campos e as mensagens propostos, que seguem D-01, D-02 e D-05 mas não têm fonte própria.
