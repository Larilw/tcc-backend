# RF-13 — Receber lote

| Campo | Valor |
|---|---|
| Status | Rascunho |
| Requisito | RF-13 |
| Regras de negócio | RN-06, RN-07, RN-08, RN-09, RN-10, RN-11, RN-12, RN-16, RN-21, RN-22 |
| Requisitos não funcionais | RNF-03, RNF-08, RNF-09, RNF-12 |
| Depende de | RF-09 |
| Branch | `feat/RF-13-receber-lote` |
| PR | — |

## 1. Objetivo

Receber os lotes de coletas que os dispositivos enviam quando têm Wi-Fi. O backend grava cada item válido, cria o turno quando vê um `trip_id` novo, aceita reenvios sem duplicar (RN-09) e devolve quais IDs estão salvos, para o Pi apagá-los da fila, e quais foram recusados e por quê.

## 2. Escopo

**Inclui:**
- `POST /api/v1/batches`, autenticado pelo token do dispositivo.
- Migração das tabelas `trip`, `collection` (com `raw_latitude` e `raw_longitude`) e `collection_conflict`.
- Criação do turno (RN-10), idempotência (RN-09), versões divergentes (RN-21), posição bruta (RN-22), aceite parcial (RN-08) e recálculo de `started_at`/`ended_at` (RN-11).
- Atualização de `last_contact_at` e `last_batch_count` (RF-13, D-21).

**Não inclui:**
- Consultas sobre as coletas (RFs 14 a 18).
- Endpoint para ver `collection_conflict` ou as posições brutas: não existe (RN-21, RN-22).

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Dispositivo ativo | Enviar lotes | — |
| Dispositivo inativo | Nada | 403, lote recusado por inteiro (RN-07, D-21) |
| Admin, Gestor | Nada (access token não é token de dispositivo) | 401 |

## 4. Contrato da API

### `POST /api/v1/batches`

- **Autenticação:** token do dispositivo em `Authorization: Bearer <token>` (RF-13).
- **Corpo:**

```json
{
  "items": [
    {
      "id": "0b9f2c1e-6f3a-4c2b-9a51-1f0e8f7b2a10",
      "trip_id": "7d4e1a90-2b6c-4f1e-8d3a-5c9b0e2f4a11",
      "type": "success",
      "recorded_at": "2026-12-26T12:30:15Z",
      "latitude": -23.5501,
      "longitude": -46.6334,
      "speed": 12.5,
      "hdop": 0.9
    }
  ]
}
```

Campos do item: `id` e `trip_id` (UUID, obrigatórios); `type` (`checkpoint`, `success` ou `issue`, obrigatório); `recorded_at` (data e hora ISO 8601 ou nulo); `latitude`, `longitude`, `speed`, `hdop` (números ou nulos). Campo ausente equivale a nulo, exceto os obrigatórios.

- **Resposta de sucesso:** `200`, mesmo que todos os itens sejam recusados:

```json
{
  "saved": ["0b9f2c1e-6f3a-4c2b-9a51-1f0e8f7b2a10"],
  "rejected": [
    { "index": 3, "id": "5a1c...", "code": "trip_other_device", "message": "O turno pertence a outro dispositivo" },
    { "index": 4, "id": null, "code": "invalid_format", "message": "Item fora do formato: type inválido" }
  ]
}
```

- **Erros (lote recusado por inteiro, nada é gravado):**

| Código HTTP | Quando | Corpo |
|---|---|---|
| 401 | Token ausente ou não corresponde a nenhum dispositivo (RN-07, D-21) | `{"detail": "Token de dispositivo inválido"}` |
| 403 | Dispositivo inativo (RN-07, D-21) | `{"detail": "Dispositivo inativo"}` |
| 413 | Mais itens que `BATCH_MAX_ITEMS` (RNF-12, D-21) | `{"detail": "Lote acima do limite de 1000 itens"}` |
| 422 | Corpo não é JSON, ou não tem `items` como lista | validação padrão do FastAPI |

Códigos de recusa por item (D-22):

| Código | Quando | Regra |
|---|---|---|
| `invalid_format` | Item não é objeto; `id` ou `trip_id` ausente ou não é UUID; `type` fora da lista; `recorded_at` não é data e hora; número não numérico | RN-08 |
| `trip_other_device` | `id` novo e `trip_id` já pertence a outro dispositivo | RN-08 |

## 5. Regras e comportamento

1. **Autenticação:** calcula o SHA-256 do token e busca o dispositivo por `token_hash` (D-13). Não achou: 401. Inativo: 403 (RN-07). Nesses casos, nada é atualizado.
2. **Tamanho:** mais itens que o limite: 413, sem gravar nem atualizar nada (RNF-12).
3. **Formato do item:** cada item é validado sozinho; o inválido vai para `rejected` com o índice, o `id` se for um UUID legível (senão `null`), o código e a mensagem (RN-08, D-22).
4. **`recorded_at`:** sem fuso, é tratado como UTC; no futuro, é aceito como veio (D-23). Nulo significa horário não confirmado (RN-12).
5. **Posição (RN-22):** `latitude` e `longitude` são gravadas como vieram em `raw_latitude` e `raw_longitude`. `position` só é preenchida, como `Point(longitude, latitude)` em SRID 4326 (RNF-03), quando as duas existem e estão na faixa; senão fica nula.
6. **Itens processados na ordem do lote.** Para cada item válido:
   1. **UUID já salvo** (em lote anterior ou antes, no mesmo lote), de qualquer dispositivo: não altera a coleta salva e o `id` vai para `saved` (RN-09). Se o conteúdo for diferente do salvo, grava uma linha em `collection_conflict` com o item recebido em `payload`, o dispositivo que enviou e o `received_at` (RN-21). Conteúdo comparado: `trip_id`, `type`, `recorded_at`, `raw_latitude`, `raw_longitude`, `speed`, `hdop`.
   2. **UUID novo e `trip_id` de outro dispositivo:** recusa com `trip_other_device` (RN-08).
   3. **UUID novo e `trip_id` novo:** cria o turno com o dispositivo do token e a UVR atual do dispositivo, mesmo que a UVR esteja inativa (RN-10, RN-06); depois grava a coleta.
   4. **UUID novo e `trip_id` do próprio dispositivo:** grava a coleta.
   5. Toda coleta gravada recebe `received_at` = horário do servidor (RN-12). `speed` e `hdop` são gravados sem regra (RN-16).
7. **Turnos afetados:** para cada turno que ganhou coleta no lote, `started_at` = menor e `ended_at` = maior `recorded_at` não nulo entre todas as coletas do turno, de qualquer tipo; sem nenhum, os dois ficam nulos (RN-11).
8. **Dispositivo:** ao final, `last_contact_at` = agora e `last_batch_count` = quantidade de itens recebidos (salvos, já salvos e recusados), inclusive com lote vazio (D-21).
9. Tudo acontece numa transação. Dois lotes simultâneos com o mesmo `trip_id` ou o mesmo `id` não podem gerar erro 500 nem duplicata (inserções com `ON CONFLICT DO NOTHING` e releitura).

## 6. Dados

- **Tabelas lidas:** `device`, `trip`, `collection`.
- **Tabelas gravadas:** `trip`, `collection`, `collection_conflict`, `device`.
- **Migração necessária:** sim. Cria `trip`, `collection` (com `raw_latitude` e `raw_longitude`, e os tipos enumerados) e `collection_conflict`, como no modelo ER.
- **Índices:** chaves primárias UUID em `trip` e `collection`; índices em `collection.trip_id`, `collection.recorded_at`, `trip.device_id`, `trip.recycling_unit_id`, `trip.started_at`; índice espacial GIST em `collection.position`; índice em `collection_conflict.collection_id`.

## 7. Critérios de pronto

- [ ] CA-01 — Dado um dispositivo ativo e um lote válido com `trip_id` novo, quando envia, então o turno é criado com o dispositivo e a UVR atual dele, as coletas são gravadas e todos os ids voltam em `saved` (RN-10).
- [ ] CA-02 — Dado um lote reenviado igual, então nada é duplicado e os ids voltam em `saved` (RN-09).
- [ ] CA-03 — Dado um UUID já salvo com conteúdo diferente (no mesmo lote, em outro lote e de outro dispositivo), então a coleta salva não muda, a versão recebida fica em `collection_conflict` e o id volta em `saved` (RN-09, RN-21).
- [ ] CA-04 — Dado um lote com itens válidos e inválidos, então os válidos são gravados e os inválidos voltam em `rejected` com índice, id (quando legível), código e mensagem (RN-08, D-22).
- [ ] CA-05 — Dado um item com `id` novo e `trip_id` de outro dispositivo, então é recusado com `trip_other_device` (RN-08).
- [ ] CA-06 — Dado posição incompleta ou fora da faixa, então a coleta é gravada com `position` nula e os valores em `raw_latitude`/`raw_longitude`; com posição válida, `position` é preenchida (RN-22).
- [ ] CA-07 — Dado `recorded_at` sem fuso, então é gravado como UTC; no futuro, como veio; nulo, fica nulo (D-23, RN-12).
- [ ] CA-08 — Dado coletas com e sem horário em lotes diferentes, então `started_at`/`ended_at` do turno são o menor e o maior horário confirmado, e ficam nulos sem nenhum (RN-11).
- [ ] CA-09 — Dado qualquer lote aceito (inclusive vazio ou todo recusado), então `last_contact_at` é atualizado e `last_batch_count` é o total de itens recebidos (D-21).
- [ ] CA-10 — Dado token inválido, então 401; dispositivo inativo, 403; lote acima do limite, 413; e nada é gravado nem atualizado (RN-07, RNF-12, D-21).
- [ ] CA-11 — Dado um dispositivo de UVR inativa, então o lote é aceito normalmente (RN-06).
- [ ] CA-12 — Dado o token antigo de um dispositivo com token regenerado, então 401 (RN-07).
- [ ] CA-13 — Dado dois lotes simultâneos com o mesmo turno e itens repetidos, então não há erro nem duplicata.
- [ ] Todos os testes da seção 8 passam.
- [ ] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [ ] Endpoint aparece correto na documentação OpenAPI, na tag "Lotes", com o esquema Bearer, o corpo, a resposta e os erros documentados (D-33).

## 8. Testes

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | unidade | Validação de item (cada caso de `invalid_format`) | recusa com código e mensagem; `id` legível preenchido | CA-04 |
| T-02 | unidade | Regra da posição (válida, incompleta, fora da faixa, nula) | `position` só no caso válido; brutos sempre | CA-06 |
| T-03 | unidade | `recorded_at` com fuso, sem fuso, futuro, nulo | UTC; como veio; nulo | CA-07 |
| T-04 | unidade | Comparação de conteúdo para divergência | iguais não divergem; qualquer campo diferente diverge | CA-03 |
| T-05 | integração | Migração | tabelas, tipos e índices criados | seção 6 |
| T-06 | API | Lote válido com turno novo | turno com dispositivo e UVR; coletas; `saved` completo | CA-01 |
| T-07 | API | Reenvio idêntico | sem duplicata; `saved` completo; nenhum conflito gravado | CA-02 |
| T-08 | API | UUID divergente no mesmo lote, em outro lote e de outro dispositivo | coleta inalterada; linhas em `collection_conflict`; `saved` | CA-03 |
| T-09 | API | Lote misto válido/inválido | válidos gravados; `rejected` com índice e código | CA-04 |
| T-10 | API | `trip_id` de outro dispositivo | `trip_other_device` | CA-05 |
| T-11 | API | Posições inválidas e válidas | colunas gravadas conforme RN-22 | CA-06 |
| T-12 | API | Horários com e sem fuso, futuro e nulo | gravados conforme D-23 | CA-07 |
| T-13 | API | Dois lotes no mesmo turno com horários diferentes e nulos | `started_at`/`ended_at` recalculados; nulos sem horário | CA-08 |
| T-14 | API | Lote vazio; lote todo recusado | 200; `last_contact_at` e `last_batch_count` atualizados | CA-09 |
| T-15 | API | Sem token; token inválido; dispositivo inativo; lote com 1001 itens | 401; 401; 403; 413; nada gravado | CA-10 |
| T-16 | API | Dispositivo em UVR inativa | 200; turno criado | CA-11 |
| T-17 | API | Token antigo após regenerar | 401 | CA-12 |
| T-18 | integração | Dois lotes concorrentes com o mesmo turno e ids repetidos | sem erro; sem duplicata | CA-13 |
| T-19 | API | Access token de usuário no lugar do token do dispositivo | 401 | seção 3 |
| T-20 | API | OpenAPI | rota, Bearer, corpo, resposta e erros documentados | D-33 |

## 9. Dependências técnicas

- GeoAlchemy2 (já no projeto) para `position`.
- Variável de ambiente nova (RNF-09, RNF-12): `BATCH_MAX_ITEMS` (padrão 1000). Entra no `.env.example` e no CI.
- O relógio do servidor (`received_at`, `last_contact_at`) deve ser injetável nos testes.

## 10. Pendências

- Confirmar o caminho, os campos, os códigos de recusa (`invalid_format`, `trip_other_device`) e as mensagens propostos, que seguem D-01, D-02, D-21 e D-22 mas não têm fonte própria.
