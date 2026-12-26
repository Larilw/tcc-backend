# RF-17 — Mapa de calor

| Campo | Valor |
|---|---|
| Status | Rascunho |
| Requisito | RF-17 |
| Regras de negócio | RN-01, RN-13, RN-15 |
| Requisitos não funcionais | RNF-03, RNF-11 |
| Depende de | RF-14 |
| Branch | `feat/RF-17-mapa-calor` |
| PR | — |

## 1. Objetivo

Devolver os pontos (latitude e longitude) das coletas com posição, filtradas por tipo, período e UVR, para o frontend desenhar o mapa de calor. O backend devolve os pontos brutos; a agregação visual fica com a biblioteca de mapa (D-28).

## 2. Escopo

**Inclui:**
- `GET /api/v1/heatmap`, com os filtros comuns do RF-14 e o filtro de tipo.

**Não inclui:**
- Agregação em grade (D-28).
- PDF do mapa (frontend).

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Admin | Pontos de qualquer UVR (RN-01) | — |
| Gestor | Pontos das UVRs vinculadas; sem vínculo, lista vazia (RN-01) | 403 ao filtrar UVR não vinculada |
| Dispositivo | Nada | 401 |

## 4. Contrato da API

### `GET /api/v1/heatmap`

- **Autenticação:** access token do usuário.
- **Parâmetros de consulta:** os filtros comuns do RF-14 (`date_from`, `date_to`, `uvr_ids`) e:

| Nome | Tipo | Obrigatório | Regras |
|---|---|---|---|
| type | `success` \| `issue` | não | sem ele, os dois tipos (D-28) |

- **Resposta de sucesso:** `200`

```json
{ "points": [ { "latitude": -23.5501, "longitude": -46.6334 } ] }
```

- **Erros:** os mesmos do RF-14 (401, 403, 404, 422), mais 422 para `type` fora da lista.

## 5. Regras e comportamento

1. Filtros, escopo e período seguem o RF-14 (RN-01, RN-13, D-03, D-04).
2. Só coletas do tipo pedido, ou `success` e `issue` sem filtro (RF-17, D-28); `checkpoint` nunca entra.
3. Só coletas com `position` preenchida; as sem posição ou com posição inválida ficam de fora (RN-15, RN-22).
4. Um ponto por coleta, sem agregação (D-28). A ordem dos pontos não é garantida.
5. Sem limite de período (D-30).

## 6. Dados

- **Tabelas lidas:** `collection`, `trip`, `recycling_unit`, `manager_recycling_unit`.
- **Tabelas gravadas:** nenhuma.
- **Migração necessária:** não.
- **Índices:** os do RF-13.

## 7. Critérios de pronto

- [ ] CA-01 — Dado coletas com posição dos três tipos, quando consulta sem `type`, então recebe os pontos de `success` e `issue`; com `type`, só os do tipo (D-28).
- [ ] CA-02 — Dado coletas sem posição, então ficam fora dos pontos (RN-15).
- [ ] CA-03 — Dado coletas fora do período (pela regra do RN-13), então ficam de fora.
- [ ] CA-04 — Dado um Gestor, então só vê pontos das UVRs vinculadas; filtrar outra dá 403; sem vínculo, vazio (RN-01).
- [ ] CA-05 — Dado `type` inválido ou datas inválidas, então 422; sem token, 401.
- [ ] Todos os testes da seção 8 passam.
- [ ] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [ ] Endpoint aparece correto na documentação OpenAPI, na tag "Consultas", com o esquema Bearer e os erros documentados (D-33).

## 8. Testes

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | API | Sem `type`; com `success`; com `issue` | tipos certos; nenhum `checkpoint` | CA-01 |
| T-02 | API | Coletas sem posição | fora | CA-02 |
| T-03 | API | Coletas fora do período | fora | CA-03 |
| T-04 | API | Gestor com e sem vínculo; filtro não vinculado | escopo; vazio; 403 | CA-04 |
| T-05 | API | `type` inválido; datas inválidas; sem token | 422; 422; 401 | CA-05 |
| T-06 | API | OpenAPI | rota, parâmetros, Bearer e erros documentados | D-33 |

## 9. Dependências técnicas

- Nenhuma dependência nova; reutiliza os filtros do RF-14.

## 10. Pendências

- Confirmar o caminho e os campos propostos, que seguem D-02 e D-28 mas não têm fonte própria.
