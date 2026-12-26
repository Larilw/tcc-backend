# RF-11 — Manter dispositivos

| Campo | Valor |
|---|---|
| Status | Rascunho |
| Requisito | RF-11 |
| Regras de negócio | RN-02, RN-03, RN-06, RN-07, RN-10 |
| Requisitos não funcionais | RNF-13 |
| Depende de | RF-09 |
| Branch | `feat/RF-11-dispositivos` |
| PR | — |

## 1. Objetivo

Permitir que o Admin liste, consulte, edite (descrição e UVR), desative e reative dispositivos. Trocar a UVR não altera os turnos já recebidos (RN-10), e desativar faz os lotes do dispositivo serem recusados (RN-07).

## 2. Escopo

**Inclui:**
- `GET /api/v1/devices` (paginado), `GET /api/v1/devices/{id}`, `PATCH /api/v1/devices/{id}`.
- `POST /api/v1/devices/{id}/deactivate` e `.../activate` (D-06).

**Não inclui:**
- Cadastro (RF-09) e token (RF-10).
- Visão de monitoramento (RF-12).
- Editar o identificador: o RF-11 só prevê descrição e UVR.

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Admin | Tudo neste RF (RN-02) | — |
| Gestor | Nada | 403 (D-05) |
| Dispositivo | Nada | 401 |

## 4. Contrato da API

Todos os endpoints: **autenticação** por access token de Admin; 401 sem token válido; 403 para Gestor. Dispositivo na resposta: o mesmo objeto do RF-09, **sem** o campo `token`.

### `GET /api/v1/devices`

| Nome | Tipo | Obrigatório | Regras |
|---|---|---|---|
| page | inteiro | não | ≥ 1, padrão 1 (RNF-13) |
| page_size | inteiro | não | 1 a 500, padrão 50 (RNF-13) |
| active | booleano | não | filtra por situação (D-07) |
| recycling_unit_id | inteiro | não | filtra por UVR (D-07) |

- **Sucesso:** `200`, ordenado por identificador (D-07), formato paginado `{ "items": [...], "total": 1, "page": 1, "page_size": 50 }`.
- **Erros:** 422 parâmetro inválido.

### `GET /api/v1/devices/{id}`

- **Sucesso:** `200`. **Erros:** 404 `{"detail": "Dispositivo não encontrado"}`.

### `PATCH /api/v1/devices/{id}`

- **Corpo** (opcionais; `identifier` não é aceito):

```json
{ "description": "Caminhão 2", "recycling_unit_id": 5 }
```

- **Sucesso:** `200`.
- **Erros:** 404 dispositivo ou UVR inexistente; 409 nova UVR inativa `{"detail": "UVR inativa não recebe novos dispositivos"}` (D-24, RN-06); 422 validação, incluindo `identifier` ou campo desconhecido no corpo.

### `POST /api/v1/devices/{id}/deactivate` e `.../activate`

- **Sucesso:** `200`; repetir sobre o mesmo estado também dá 200. **Erros:** 404.

## 5. Regras e comportamento

1. Trocar a UVR só afeta turnos que chegarem depois; turnos já recebidos mantêm a UVR que tinham (RN-10).
2. Não pode mover o dispositivo para UVR inativa (D-24). Manter a UVR atual, mesmo que ela tenha sido desativada, é permitido (não é mudança).
3. Desativar: `active = false`; os lotes passam a ser recusados por inteiro com 403 (RN-07, D-21). O token não muda.
4. Reativar: `active = true`; o token anterior volta a valer (D-20).
5. Não há exclusão física (RN-03).
6. A resposta nunca traz `token_hash` nem o token.

## 6. Dados

- **Tabelas lidas:** `device`, `recycling_unit`.
- **Tabelas gravadas:** `device`.
- **Migração necessária:** não.
- **Índices:** os do RF-09.

## 7. Critérios de pronto

- [ ] CA-01 — Dado vários dispositivos, quando o Admin lista, então recebe a página certa, por identificador, com os filtros `active` e `recycling_unit_id`.
- [ ] CA-02 — Dado um dispositivo, quando edita a descrição e a UVR (ativa), então recebe 200 com os dados novos.
- [ ] CA-03 — Dado um turno já recebido, quando a UVR do dispositivo muda, então o turno continua com a UVR antiga (RN-10).
- [ ] CA-04 — Dado uma UVR inativa como destino, então recebe 409 (D-24); UVR inexistente, 404.
- [ ] CA-05 — Dado uma edição com `identifier`, então recebe 422 e o identificador não muda.
- [ ] CA-06 — Dado um dispositivo desativado e depois reativado, então `active` alterna e o mesmo token volta a valer (D-20).
- [ ] CA-07 — Dado um Gestor, então recebe 403; sem token, 401; id inexistente, 404.
- [ ] Todos os testes da seção 8 passam.
- [ ] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [ ] Endpoints aparecem corretos na documentação OpenAPI, na tag "Dispositivos", com o esquema Bearer e os erros documentados (D-33).

## 8. Testes

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | API | Listar com paginação e filtros | ordem por identificador; `total` certo | CA-01 |
| T-02 | API | Consultar por id | 200 sem token nem hash | seção 5 |
| T-03 | API | Editar descrição e UVR ativa | 200 | CA-02 |
| T-04 | integração | Trocar a UVR com turno existente | turno mantém `recycling_unit_id` antigo | CA-03 |
| T-05 | API | Mover para UVR inativa; para UVR inexistente | 409; 404 | CA-04 |
| T-06 | API | Editar mantendo UVR atual já desativada | 200 | seção 5 |
| T-07 | API | Editar com `identifier` | 422 | CA-05 |
| T-08 | API | Desativar e reativar | `active` alterna; mesmo `token_hash` | CA-06 |
| T-09 | API | Gestor; sem token; id inexistente | 403; 401; 404 | CA-07 |
| T-10 | API | OpenAPI | tag, Bearer e erros documentados | D-33 |

## 9. Dependências técnicas

- Nenhuma dependência nova.
- O T-04 insere o turno direto no banco, se a tabela `trip` (RF-13) já existir; se o RF-11 for implementado antes do RF-13, o T-04 passa para o RF-13.

## 10. Pendências

- Confirmar os caminhos, os campos e as mensagens propostos, que seguem D-01, D-02 e D-05 mas não têm fonte própria.
