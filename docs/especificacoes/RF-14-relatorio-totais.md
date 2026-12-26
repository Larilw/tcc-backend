# RF-14 — Relatório de totais

| Campo | Valor |
|---|---|
| Status | Rascunho |
| Requisito | RF-14 |
| Regras de negócio | RN-01, RN-06, RN-13, RN-14 |
| Requisitos não funcionais | RNF-11 |
| Depende de | RF-06, RF-07, RF-13 |
| Branch | `feat/RF-14-relatorio-totais` |
| PR | — |

## 1. Objetivo

Devolver, para cada UVR e cada dia do período, o total de coletas `success` e `issue`, para o frontend montar as estatísticas. O RF também cria os filtros comuns das consultas (período e UVR) e a regra de "período da coleta" (RN-13), que os RFs 15 a 18 reutilizam.

## 2. Escopo

**Inclui:**
- `GET /api/v1/reports/daily-totals`.
- Filtros comuns de período (D-03) e UVR (D-04), com o escopo do RF-07 (RN-01).
- Expressão do horário efetivo da coleta: `recorded_at`, senão `started_at` do turno, senão `received_at` (RN-13).

**Não inclui:**
- Lista, CSV, mapa e rotas (RFs 15 a 18).
- PDF das estatísticas (frontend, seção 1 dos requisitos).

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Admin | Totais de qualquer UVR (RN-01) | — |
| Gestor | Totais das UVRs vinculadas; sem vínculo, lista vazia (RN-01) | 403 ao filtrar UVR não vinculada |
| Dispositivo | Nada | 401 |

## 4. Contrato da API

### `GET /api/v1/reports/daily-totals`

- **Autenticação:** access token do usuário.
- **Parâmetros de consulta (filtros comuns):**

| Nome | Tipo | Obrigatório | Regras |
|---|---|---|---|
| date_from | data AAAA-MM-DD | sim | início, inclusivo, no fuso do RNF-11 (D-03) |
| date_to | data AAAA-MM-DD | sim | fim, inclusivo; não pode ser anterior a `date_from` |
| uvr_ids | inteiro, repetível | não | sem ele, todas as UVRs do escopo (D-04) |

- **Resposta de sucesso:** `200`; UVRs ordenadas por nome, dias em ordem crescente:

```json
{
  "date_from": "2026-12-01",
  "date_to": "2026-12-03",
  "recycling_units": [
    {
      "id": 3, "name": "UVR Centro", "active": true,
      "days": [
        { "date": "2026-12-01", "success": 12, "issue": 2 },
        { "date": "2026-12-02", "success": 0, "issue": 0 },
        { "date": "2026-12-03", "success": 7, "issue": 1 }
      ]
    }
  ]
}
```

- **Erros:**

| Código HTTP | Quando | Corpo |
|---|---|---|
| 401 | Sem token válido | `{"detail": "Não autenticado"}` |
| 403 | `uvr_ids` com UVR fora do escopo do Gestor (RN-01) | `{"detail": "Acesso negado à UVR 5"}` |
| 404 | `uvr_ids` com UVR inexistente | `{"detail": "UVR não encontrada: 9"}` |
| 422 | Datas ausentes, inválidas ou `date_to` anterior a `date_from` | validação padrão do FastAPI |

## 5. Regras e comportamento

1. As UVRs consideradas vêm da função de escopo do RF-07 (RN-01, D-04): todas as do filtro ou, sem filtro, todas as do escopo, **inclusive inativas** (D-25, RN-06).
2. Só entram coletas `success` e `issue` (RN-14) de turnos cuja UVR (a do turno, RN-10) está entre as consideradas.
3. O dia da coleta é a data, no fuso `TIMEZONE` (RNF-11), do horário efetivo: `recorded_at`, senão `started_at` do turno, senão `received_at` (RN-13).
4. Uma coleta entra no período se esse dia está entre `date_from` e `date_to`, inclusive (D-03).
5. Cada UVR traz todos os dias do período, com zero nos dias sem coleta (D-25).
6. Gestor sem vínculo e sem filtro: `recycling_units` vazio (RN-01).
7. Não há limite de tamanho do período (D-30).

## 6. Dados

- **Tabelas lidas:** `collection`, `trip`, `recycling_unit`, `manager_recycling_unit`.
- **Tabelas gravadas:** nenhuma.
- **Migração necessária:** não.
- **Índices:** os do RF-13 (`trip.recycling_unit_id`, `collection.trip_id`, `collection.recorded_at`).

## 7. Critérios de pronto

- [ ] CA-01 — Dado coletas de dois tipos em dias diferentes, quando consulta o período, então cada UVR traz os totais certos de `success` e `issue` por dia, e os `checkpoint` não contam (RN-14).
- [ ] CA-02 — Dado uma coleta às 23h30 de um dia no fuso configurado (02h30 UTC do dia seguinte), então ela conta no dia local (RNF-11).
- [ ] CA-03 — Dado coletas sem `recorded_at`, então contam pelo `started_at` do turno, e sem ele, pelo `received_at` (RN-13).
- [ ] CA-04 — Dado dias sem coleta e UVR sem nenhuma coleta (inclusive inativa), então aparecem com zero (D-25).
- [ ] CA-05 — Dado um Gestor, então vê só as UVRs vinculadas; filtrar UVR não vinculada dá 403; sem vínculo, lista vazia (RN-01).
- [ ] CA-06 — Dado um Admin sem filtro, então vê todas as UVRs; com `uvr_ids`, só as filtradas; UVR inexistente, 404.
- [ ] CA-07 — Dado datas ausentes ou invertidas, então 422; sem token, 401.
- [ ] CA-08 — Dado um turno de dispositivo que mudou de UVR, então as coletas contam na UVR do turno (RN-10).
- [ ] Todos os testes da seção 8 passam.
- [ ] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [ ] Endpoint aparece correto na documentação OpenAPI, na tag "Consultas", com o esquema Bearer e os erros documentados (D-33).

## 8. Testes

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | unidade | Validação dos filtros comuns | datas obrigatórias; `date_to` < `date_from` recusado | CA-07 |
| T-02 | integração | Horário efetivo nos três casos | `recorded_at`; `started_at`; `received_at` | CA-03 |
| T-03 | integração | Agrupamento por dia local perto da meia-noite | dia local correto | CA-02 |
| T-04 | API | Totais com os três tipos | só `success` e `issue` | CA-01 |
| T-05 | API | Dias e UVRs sem coleta, inclusive UVR inativa | zeros | CA-04 |
| T-06 | API | Gestor com vínculos, com filtro não vinculado, sem vínculo | só vinculadas; 403; vazio | CA-05 |
| T-07 | API | Admin sem filtro, com filtro, com UVR inexistente | todas; filtradas; 404 | CA-06 |
| T-08 | API | Datas ausentes ou invertidas; sem token | 422; 401 | CA-07 |
| T-09 | API | Turno com UVR diferente da atual do dispositivo | conta na UVR do turno | CA-08 |
| T-10 | API | OpenAPI | rota, parâmetros, Bearer e erros documentados | D-33 |

## 9. Dependências técnicas

- Nenhuma dependência nova.
- Variável de ambiente nova (RNF-09, RNF-11): `TIMEZONE` (padrão `America/Sao_Paulo`). Entra no `.env.example`.

## 10. Pendências

- Confirmar o caminho, os campos, as mensagens e a recusa de `date_to` anterior a `date_from` (422) propostos, que seguem D-01 a D-05 mas não têm fonte própria.
