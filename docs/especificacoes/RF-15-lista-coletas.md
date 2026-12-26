# RF-15 — Lista de coletas

| Campo | Valor |
|---|---|
| Status | Rascunho |
| Requisito | RF-15 |
| Regras de negócio | RN-01, RN-12, RN-13, RN-14, RN-15, RN-16 |
| Requisitos não funcionais | RNF-11, RNF-13 |
| Depende de | RF-14 |
| Branch | `feat/RF-15-lista-coletas` |
| PR | — |

## 1. Objetivo

Devolver a lista paginada das coletas `success` e `issue` filtradas por período e UVR, marcando as de horário não confirmado, para o Admin e o Gestor conferirem os registros.

## 2. Escopo

**Inclui:**
- `GET /api/v1/collections`, com os filtros comuns do RF-14 e paginação (RNF-13).

**Não inclui:**
- Exportação CSV (RF-16).
- Posição bruta e versões divergentes (RN-21, RN-22): não são expostas.

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Admin | Coletas de qualquer UVR (RN-01) | — |
| Gestor | Coletas das UVRs vinculadas; sem vínculo, lista vazia (RN-01) | 403 ao filtrar UVR não vinculada |
| Dispositivo | Nada | 401 |

## 4. Contrato da API

### `GET /api/v1/collections`

- **Autenticação:** access token do usuário.
- **Parâmetros de consulta:** os filtros comuns do RF-14 (`date_from`, `date_to`, `uvr_ids`) e:

| Nome | Tipo | Obrigatório | Regras |
|---|---|---|---|
| page | inteiro | não | ≥ 1, padrão 1 (RNF-13) |
| page_size | inteiro | não | 1 a 500, padrão 50 (RNF-13) |

- **Resposta de sucesso:** `200`

```json
{
  "items": [
    {
      "id": "0b9f2c1e-6f3a-4c2b-9a51-1f0e8f7b2a10",
      "recycling_unit_name": "UVR Centro",
      "device_identifier": "pi-centro-01",
      "trip_id": "7d4e1a90-2b6c-4f1e-8d3a-5c9b0e2f4a11",
      "type": "success",
      "recorded_at": "2026-12-26T12:30:15Z",
      "time_confirmed": true,
      "latitude": -23.5501,
      "longitude": -46.6334,
      "speed": 12.5,
      "hdop": 0.9,
      "received_at": "2026-12-26T12:45:00Z"
    }
  ],
  "total": 1, "page": 1, "page_size": 50
}
```

- **Erros:** os mesmos do RF-14 (401, 403, 404, 422), mais 422 para `page` e `page_size` inválidos.

## 5. Regras e comportamento

1. Filtros, escopo e período seguem o RF-14 (RN-01, RN-13, D-03, D-04); só `success` e `issue` (RN-14).
2. `time_confirmed` é falso quando `recorded_at` é nulo (RN-12, RN-13); nesse caso `recorded_at` vem nulo.
3. `latitude` e `longitude` vêm de `position`; nulas quando a coleta não tem posição válida (RN-15, RN-22).
4. `recycling_unit_name` é o nome da UVR do turno, e `device_identifier` o identificador do dispositivo do turno (D-26).
5. Ordem: horário efetivo decrescente (mais recentes primeiro, D-26), desempate por `id`.
6. `speed` e `hdop` são devolvidos como gravados (RN-16).

## 6. Dados

- **Tabelas lidas:** `collection`, `trip`, `device`, `recycling_unit`, `manager_recycling_unit`.
- **Tabelas gravadas:** nenhuma.
- **Migração necessária:** não.
- **Índices:** os do RF-13.

## 7. Critérios de pronto

- [ ] CA-01 — Dado coletas no período, então a lista traz só `success` e `issue`, com nome da UVR e identificador do dispositivo (RN-14, D-26).
- [ ] CA-02 — Dado coletas sem `recorded_at`, então aparecem com `time_confirmed` falso e entram no período pela regra do RN-13.
- [ ] CA-03 — Dado coleta sem posição válida, então aparece com `latitude` e `longitude` nulas (RN-15).
- [ ] CA-04 — Dado várias coletas, então vêm das mais recentes para as mais antigas, paginadas, com `total` certo (D-26, RNF-13).
- [ ] CA-05 — Dado um Gestor, então só vê coletas das UVRs vinculadas; filtrar outra dá 403; sem vínculo, vazio (RN-01).
- [ ] CA-06 — Dado parâmetros inválidos, então 422; sem token, 401.
- [ ] Todos os testes da seção 8 passam.
- [ ] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [ ] Endpoint aparece correto na documentação OpenAPI, na tag "Consultas", com o esquema Bearer e os erros documentados (D-33).

## 8. Testes

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | API | Lista com os três tipos | só `success` e `issue`; nomes certos | CA-01 |
| T-02 | API | Coletas sem `recorded_at` (com e sem `started_at`) | `time_confirmed` falso; período pelo RN-13 | CA-02 |
| T-03 | API | Coleta sem posição | coordenadas nulas | CA-03 |
| T-04 | API | Ordem e paginação | decrescente; páginas e `total` certos | CA-04 |
| T-05 | API | Gestor com e sem vínculo; filtro não vinculado | escopo aplicado; vazio; 403 | CA-05 |
| T-06 | API | Parâmetros inválidos; sem token | 422; 401 | CA-06 |
| T-07 | API | OpenAPI | rota, parâmetros, Bearer e erros documentados | D-33 |

## 9. Dependências técnicas

- Nenhuma dependência nova; reutiliza os filtros e o horário efetivo do RF-14.

## 10. Pendências

- Confirmar o caminho e os nomes de campos propostos (`recycling_unit_name`, `device_identifier`, `time_confirmed`), que seguem D-02 e D-26 mas não têm fonte própria.
