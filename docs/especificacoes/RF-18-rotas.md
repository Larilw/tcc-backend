# RF-18 — Rotas

| Campo | Valor |
|---|---|
| Status | Rascunho |
| Requisito | RF-18 |
| Regras de negócio | RN-01, RN-10, RN-11, RN-15 |
| Requisitos não funcionais | RNF-03, RNF-11 |
| Depende de | RF-14 |
| Branch | `feat/RF-18-rotas` |
| PR | — |

## 1. Objetivo

Devolver os turnos do período e das UVRs filtradas, cada um com os seus checkpoints com posição ordenados por horário, para o frontend desenhar o trajeto percorrido.

## 2. Escopo

**Inclui:**
- `GET /api/v1/routes`, com os filtros comuns do RF-14.

**Não inclui:**
- Coletas `success` e `issue` na rota: o RF-18 fala só dos checkpoints (elas aparecem no mapa de calor, RF-17).
- Turnos sem horário confirmado (D-29).

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Admin | Rotas de qualquer UVR (RN-01) | — |
| Gestor | Rotas das UVRs vinculadas; sem vínculo, lista vazia (RN-01) | 403 ao filtrar UVR não vinculada |
| Dispositivo | Nada | 401 |

## 4. Contrato da API

### `GET /api/v1/routes`

- **Autenticação:** access token do usuário.
- **Parâmetros de consulta:** os filtros comuns do RF-14 (`date_from`, `date_to`, `uvr_ids`).
- **Resposta de sucesso:** `200`; turnos ordenados por `started_at`:

```json
{
  "trips": [
    {
      "id": "7d4e1a90-2b6c-4f1e-8d3a-5c9b0e2f4a11",
      "recycling_unit_name": "UVR Centro",
      "device_identifier": "pi-centro-01",
      "started_at": "2026-12-26T11:00:00Z",
      "ended_at": "2026-12-26T15:20:00Z",
      "checkpoints": [
        { "latitude": -23.5501, "longitude": -46.6334, "recorded_at": "2026-12-26T11:00:05Z" }
      ]
    }
  ]
}
```

- **Erros:** os mesmos do RF-14 (401, 403, 404, 422).

## 5. Regras e comportamento

1. Escopo e filtro de UVR seguem o RF-14 (RN-01, D-04), pela UVR do turno (RN-10).
2. Entra o turno cujo `started_at`, convertido para o fuso `TIMEZONE` (RNF-11), cai num dia entre `date_from` e `date_to`, inclusive (D-29, D-03). Turno com `started_at` nulo fica de fora (D-29).
3. Checkpoints: coletas `checkpoint` do turno com `position` e `recorded_at` preenchidos, ordenadas por `recorded_at` (RF-18, RN-15). Checkpoint sem posição ou sem horário fica de fora (RN-15).
4. Turno sem nenhum checkpoint que passe no passo 3 fica de fora (D-29).
5. `started_at` e `ended_at` são os do turno (RN-11). `recycling_unit_name` e `device_identifier` seguem o padrão da lista de coletas (D-26).
6. Sem limite de período (D-30).

## 6. Dados

- **Tabelas lidas:** `trip`, `collection`, `device`, `recycling_unit`, `manager_recycling_unit`.
- **Tabelas gravadas:** nenhuma.
- **Migração necessária:** não.
- **Índices:** os do RF-13 (`trip.started_at`, `collection.trip_id`).

## 7. Critérios de pronto

- [ ] CA-01 — Dado turnos com checkpoints, quando consulta o período, então cada turno traz os checkpoints com posição ordenados por `recorded_at`.
- [ ] CA-02 — Dado um turno com `started_at` fora do período ou nulo, então fica de fora (D-29).
- [ ] CA-03 — Dado checkpoints sem posição ou sem horário, e coletas `success`/`issue`, então não aparecem nos checkpoints (RN-15).
- [ ] CA-04 — Dado um turno sem nenhum checkpoint válido, então fica de fora (D-29).
- [ ] CA-05 — Dado um turno iniciado às 23h30 do último dia do período no fuso configurado, então entra (RNF-11).
- [ ] CA-06 — Dado um Gestor, então só vê turnos das UVRs vinculadas; filtrar outra dá 403; sem vínculo, vazio (RN-01).
- [ ] CA-07 — Dado datas inválidas, então 422; sem token, 401.
- [ ] Todos os testes da seção 8 passam.
- [ ] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [ ] Endpoint aparece correto na documentação OpenAPI, na tag "Consultas", com o esquema Bearer e os erros documentados (D-33).

## 8. Testes

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | API | Dois turnos com checkpoints fora de ordem | turnos por `started_at`; checkpoints por `recorded_at` | CA-01 |
| T-02 | API | Turno fora do período; turno com `started_at` nulo | fora | CA-02 |
| T-03 | API | Checkpoint sem posição, sem horário; coletas `success`/`issue` | fora dos checkpoints | CA-03 |
| T-04 | API | Turno só com checkpoints inválidos | fora | CA-04 |
| T-05 | API | Turno às 23h30 locais do último dia | dentro | CA-05 |
| T-06 | API | Gestor com e sem vínculo; filtro não vinculado | escopo; vazio; 403 | CA-06 |
| T-07 | API | Datas inválidas; sem token | 422; 401 | CA-07 |
| T-08 | API | OpenAPI | rota, parâmetros, Bearer e erros documentados | D-33 |

## 9. Dependências técnicas

- Nenhuma dependência nova; reutiliza os filtros do RF-14.

## 10. Pendências

- Confirmar o caminho e os campos propostos, que seguem D-02, D-26 e D-29 mas não têm fonte própria.
