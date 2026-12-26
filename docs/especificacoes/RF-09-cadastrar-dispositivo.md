# RF-09 — Cadastrar dispositivo

| Campo | Valor |
|---|---|
| Status | Rascunho |
| Requisito | RF-09 |
| Regras de negócio | RN-02, RN-06, RN-07 |
| Requisitos não funcionais | RNF-08 |
| Depende de | RF-07 |
| Branch | `feat/RF-09-cadastrar-dispositivo` |
| PR | — |

## 1. Objetivo

Permitir que o Admin cadastre um dispositivo (Raspberry Pi ou TV box) ligado a uma UVR. O backend gera o token que o dispositivo vai usar no envio de lotes, mostra esse token uma única vez e guarda só o hash (RNF-08).

## 2. Escopo

**Inclui:**
- `POST /api/v1/devices`.
- Migração da tabela `device`.
- Geração do token e do hash (D-13).

**Não inclui:**
- Regenerar o token (RF-10).
- Listar, consultar, editar, desativar e reativar (RF-11).
- Autenticação do dispositivo no envio de lotes (RF-13).

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Admin | Cadastrar dispositivos (RN-02) | — |
| Gestor | Nada | 403 (D-05) |
| Dispositivo | Nada | 401 |

## 4. Contrato da API

### `POST /api/v1/devices`

- **Autenticação:** access token de Admin.
- **Corpo:**

```json
{ "identifier": "pi-centro-01", "description": "Caminhão 1", "recycling_unit_id": 3 }
```

- **Resposta de sucesso:** `201`; o `token` só aparece nesta resposta e na do RF-10:

```json
{
  "id": 10,
  "identifier": "pi-centro-01",
  "description": "Caminhão 1",
  "recycling_unit": { "id": 3, "name": "UVR Centro" },
  "active": true,
  "last_contact_at": null,
  "last_batch_count": null,
  "created_at": "2026-12-26T13:00:00Z",
  "token": "<token opaco>"
}
```

- **Erros:**

| Código HTTP | Quando | Corpo |
|---|---|---|
| 401 | Sem token válido | `{"detail": "Não autenticado"}` |
| 403 | Chamada por Gestor | `{"detail": "Acesso negado"}` |
| 404 | UVR inexistente | `{"detail": "UVR não encontrada"}` |
| 409 | Identificador já usado (D-05); UVR inativa (RN-06) | `{"detail": "Já existe um dispositivo com esse identificador"}` / `{"detail": "UVR inativa não recebe novos dispositivos"}` |
| 422 | `identifier` vazio ou acima de 64 caracteres; `description` vazia ou acima de 255; campo ausente | validação padrão do FastAPI |

## 5. Regras e comportamento

1. O identificador é único entre todos os dispositivos, ativos e inativos (RF-09). A comparação é exata.
2. A UVR precisa existir e estar ativa (RN-06).
3. O token é gerado com `secrets.token_urlsafe(32)` e gravado como SHA-256 em `token_hash` (RNF-08, D-13). O token em claro não é gravado nem registrado em log.
4. O dispositivo nasce ativo, com `last_contact_at` e `last_batch_count` nulos.

## 6. Dados

- **Tabelas lidas:** `recycling_unit`, `device`.
- **Tabelas gravadas:** `device`.
- **Migração necessária:** sim; cria `device`, como no modelo ER.
- **Índices:** `device.identifier` único; `device.token_hash` único (busca direta no RF-13, D-13); índice em `device.recycling_unit_id`.

## 7. Critérios de pronto

- [ ] CA-01 — Dado um Admin e uma UVR ativa, quando cadastra um dispositivo válido, então recebe 201 com o token, e no banco fica só o hash SHA-256 dele.
- [ ] CA-02 — Dado um identificador já usado, quando cadastra, então recebe 409.
- [ ] CA-03 — Dado uma UVR inativa, quando cadastra nela, então recebe 409 (RN-06); UVR inexistente, 404.
- [ ] CA-04 — Dado campos inválidos, então recebe 422.
- [ ] CA-05 — Dado um Gestor, então recebe 403; sem token, 401.
- [ ] Todos os testes da seção 8 passam.
- [ ] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [ ] Endpoint aparece correto na documentação OpenAPI, na tag "Dispositivos", com o esquema Bearer e os erros documentados (D-33).

## 8. Testes

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | integração | Migração | tabela e índices únicos criados | seção 6 |
| T-02 | API | Cadastro válido | 201; `token` presente; `token_hash` = SHA-256 do token | CA-01 |
| T-03 | API | Identificador repetido | 409 | CA-02 |
| T-04 | API | UVR inativa; UVR inexistente | 409; 404 | CA-03 |
| T-05 | API | Campos inválidos | 422 | CA-04 |
| T-06 | API | Gestor; sem token | 403; 401 | CA-05 |
| T-07 | API | OpenAPI | tag, Bearer e erros documentados | D-33 |

## 9. Dependências técnicas

- Nenhuma dependência nova (`secrets` e `hashlib` da biblioteca padrão).

## 10. Pendências

- Confirmar o caminho, os campos e as mensagens propostos, que seguem D-01, D-02 e D-05 mas não têm fonte própria.
