# RF-12 — Monitorar dispositivos

| Campo | Valor |
|---|---|
| Status | Rascunho |
| Requisito | RF-12 |
| Regras de negócio | RN-02 |
| Requisitos não funcionais | RNF-13 |
| Depende de | RF-09 |
| Branch | `feat/RF-12-monitorar-dispositivos` |
| PR | — |

## 1. Objetivo

Dar ao Admin uma visão de monitoramento dos dispositivos, com o último contato, a quantidade de itens do último lote e a situação, para identificar quem parou de enviar. O backend devolve só os dados brutos, sem status calculado (RF-12, decisão "Status do dispositivo" da seção 7).

## 2. Escopo

**Inclui:**
- `GET /api/v1/devices/monitoring`, endpoint próprio (D-31).

**Não inclui:**
- Status calculado (online/offline): não existe (RF-12).
- Atualização de `last_contact_at` e `last_batch_count` (RF-13).

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Admin | Ver o monitoramento (RN-02) | — |
| Gestor | Nada | 403 (D-05) |
| Dispositivo | Nada | 401 |

## 4. Contrato da API

### `GET /api/v1/devices/monitoring`

- **Autenticação:** access token de Admin.
- **Parâmetros de consulta:**

| Nome | Tipo | Obrigatório | Regras |
|---|---|---|---|
| page | inteiro | não | ≥ 1, padrão 1 (RNF-13) |
| page_size | inteiro | não | 1 a 500, padrão 50 (RNF-13) |
| active | booleano | não | filtra por situação (D-07) |
| recycling_unit_id | inteiro | não | filtra por UVR (D-07) |

- **Resposta de sucesso:** `200`

```json
{
  "items": [
    {
      "id": 10, "identifier": "pi-centro-01", "description": "Caminhão 1",
      "recycling_unit": { "id": 3, "name": "UVR Centro" },
      "active": true,
      "last_contact_at": "2026-12-26T12:40:00Z",
      "last_batch_count": 42
    }
  ],
  "total": 1, "page": 1, "page_size": 50
}
```

- **Erros:**

| Código HTTP | Quando | Corpo |
|---|---|---|
| 401 | Sem token válido | `{"detail": "Não autenticado"}` |
| 403 | Chamada por Gestor | `{"detail": "Acesso negado"}` |
| 422 | Parâmetro inválido | validação padrão do FastAPI |

## 5. Regras e comportamento

1. Ordena pelo último contato, do mais antigo para o mais recente (D-31). Dispositivos que nunca enviaram (`last_contact_at` nulo) vêm primeiro (D-38); empates por identificador.
2. Os campos são os valores gravados, sem cálculo (RF-12).
3. A rota é registrada antes de `/devices/{id}`, para não ser confundida com um id.

## 6. Dados

- **Tabelas lidas:** `device`, `recycling_unit`.
- **Tabelas gravadas:** nenhuma.
- **Migração necessária:** não.
- **Índices:** índice em `device.last_contact_at`.

## 7. Critérios de pronto

- [ ] CA-01 — Dado dispositivos com contatos diferentes e um sem contato, quando o Admin consulta, então recebe primeiro o sem contato e depois do mais antigo ao mais recente.
- [ ] CA-02 — Dado os filtros `active` e `recycling_unit_id`, então só os dispositivos correspondentes aparecem, com paginação e `total`.
- [ ] CA-03 — Dado os campos devolvidos, então são exatamente os gravados, sem status calculado.
- [ ] CA-04 — Dado um Gestor, então recebe 403; sem token, 401.
- [ ] Todos os testes da seção 8 passam.
- [ ] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [ ] Endpoint aparece correto na documentação OpenAPI, na tag "Dispositivos", com o esquema Bearer e os erros documentados (D-33).

## 8. Testes

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | API | Três dispositivos (sem contato, antigo, recente) | ordem: sem contato, antigo, recente | CA-01 |
| T-02 | API | Filtros e paginação | itens e `total` certos | CA-02 |
| T-03 | API | Campos da resposta | iguais aos gravados; sem campo de status | CA-03 |
| T-04 | API | `/devices/monitoring` não cai na rota `/devices/{id}` | 200 com a lista | seção 5 |
| T-05 | API | Gestor; sem token | 403; 401 | CA-04 |
| T-06 | API | OpenAPI | rota, Bearer e erros documentados | D-33 |

## 9. Dependências técnicas

- Nenhuma dependência nova.

## 10. Pendências

- Confirmar o caminho e os campos propostos, que seguem D-02 e D-31 mas não têm fonte própria.
