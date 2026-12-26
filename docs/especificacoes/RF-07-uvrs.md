# RF-07 — Manter UVRs

| Campo | Valor |
|---|---|
| Status | Rascunho |
| Requisito | RF-07 |
| Regras de negócio | RN-01, RN-02, RN-03, RN-06, RN-19 |
| Requisitos não funcionais | RNF-03, RNF-04, RNF-13 |
| Depende de | RF-01, RF-08 |
| Branch | `feat/RF-07-uvrs` |
| PR | — |

## 1. Objetivo

Permitir que o Admin cadastre e mantenha as UVRs, com nome, endereço e localização, e que o Gestor consulte as UVRs vinculadas a ele (D-18). O RF também cria a regra de escopo por UVR (RN-01), que as consultas dos RFs 14 a 18 vão reutilizar.

## 2. Escopo

**Inclui:**
- Criar, listar (paginado), consultar, editar, desativar e reativar UVRs.
- Leitura pelo Gestor, restrita às UVRs vinculadas (D-18).
- Migração das tabelas `address`, `recycling_unit` e `manager_recycling_unit`.
- Função de escopo: devolve as UVRs que o usuário pode ver (todas para Admin, as vinculadas para Gestor) e confere um filtro `uvr_ids` (RN-01, D-04, D-05).

**Não inclui:**
- Endpoints de vínculo gestor–UVR (RF-06).
- Dispositivos da UVR (RF-09 e RF-11).

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Admin | Tudo neste RF, em qualquer UVR (RN-02) | — |
| Gestor | Listar e consultar só as UVRs vinculadas (D-18) | 403 ao consultar UVR não vinculada ou ao criar, editar, desativar e reativar |
| Dispositivo | Nada | 401 |

## 4. Contrato da API

UVR na resposta:

```json
{
  "id": 3,
  "name": "UVR Centro",
  "address": {
    "street": "Rua A", "number": "100", "complement": null, "neighborhood": "Centro",
    "postal_code": "01001000",
    "city": { "id": 3550308, "name": "São Paulo", "state_code": "SP" }
  },
  "latitude": -23.55, "longitude": -46.63,
  "active": true,
  "created_at": "2026-12-26T13:00:00Z"
}
```

### `POST /api/v1/recycling-units`

- **Autenticação:** access token de Admin.
- **Corpo:**

```json
{
  "name": "UVR Centro",
  "address": { "street": "Rua A", "number": "100", "complement": null, "neighborhood": "Centro", "postal_code": "01001-000", "city_id": 3550308 },
  "latitude": -23.55, "longitude": -46.63
}
```

- **Sucesso:** `201` com a UVR.
- **Erros:** 401; 403 Gestor; 404 cidade inexistente `{"detail": "Cidade não encontrada"}`; 409 nome já usado `{"detail": "Já existe uma UVR com esse nome"}` (RN-19); 422 validação.

Validações (modelo ER, D-17): `name` 1–120; `street` 1–200; `number` até 10, opcional; `complement` até 100, opcional; `neighborhood` 1–100; `postal_code` com 8 dígitos, com ou sem hífen; `latitude` −90 a 90; `longitude` −180 a 180; todos os não opcionais obrigatórios.

### `GET /api/v1/recycling-units`

| Nome | Tipo | Obrigatório | Regras |
|---|---|---|---|
| page | inteiro | não | ≥ 1, padrão 1 (RNF-13) |
| page_size | inteiro | não | 1 a 500, padrão 50 (RNF-13) |
| active | booleano | não | filtra por situação (D-07) |

- **Autenticação:** access token de Admin ou Gestor.
- **Sucesso:** `200`, ordenado por nome (D-07), no formato paginado `{ "items": [...], "total": 1, "page": 1, "page_size": 50 }`. Admin vê todas; Gestor só as vinculadas, e sem vínculo recebe lista vazia (RN-01, D-18).

### `GET /api/v1/recycling-units/{id}`

- **Autenticação:** Admin ou Gestor.
- **Sucesso:** `200`. **Erros:** 404 inexistente `{"detail": "UVR não encontrada"}`; 403 Gestor sem vínculo com a UVR.

### `PATCH /api/v1/recycling-units/{id}`

- **Autenticação:** Admin.
- **Corpo:** os mesmos campos do POST, todos opcionais; `address`, se enviado, vem completo.
- **Sucesso:** `200`. **Erros:** 404 UVR ou cidade inexistente; 409 nome já usado por outra UVR; 422 validação.

### `POST /api/v1/recycling-units/{id}/deactivate` e `.../activate`

- **Autenticação:** Admin.
- **Sucesso:** `200` com a UVR; repetir sobre o mesmo estado também dá 200. **Erros:** 404.

## 5. Regras e comportamento

1. O nome é único entre todas as UVRs, ativas e inativas (RN-19). A comparação é exata.
2. O CEP é aceito com ou sem hífen e gravado só com os 8 dígitos (D-17).
3. Latitude e longitude são gravadas em `location` como `GEOMETRY(Point, 4326)` (RNF-03) e devolvidas como `latitude`/`longitude` (D-02).
4. Cada UVR tem um endereço próprio (`address_id` único no ER); editar o endereço atualiza esse registro.
5. Desativar: `active = false`. O histórico continua consultável, os vínculos ficam e os dispositivos dela seguem enviando lotes (RN-03, RN-06). As travas de novos vínculos e novos dispositivos ficam nos RFs 06, 09 e 11.
6. **Escopo (RN-01, D-04, D-05):** a função recebe o usuário e o `uvr_ids` opcional. Sem filtro, devolve todas as UVRs (Admin) ou as vinculadas (Gestor, possivelmente nenhuma). Com filtro: id inexistente → 404; id existente fora do escopo → 403; senão, devolve os ids do filtro.

## 6. Dados

- **Tabelas lidas:** `recycling_unit`, `address`, `city`, `state`, `manager_recycling_unit`.
- **Tabelas gravadas:** `recycling_unit`, `address`.
- **Migração necessária:** sim. Cria `address`, `recycling_unit` (com `name` único) e `manager_recycling_unit`, como no modelo ER.
- **Índices:** `recycling_unit.name` único; `recycling_unit.address_id` único; índice espacial em `location` não é necessário neste RF.

## 7. Critérios de pronto

- [ ] CA-01 — Dado um Admin, quando cria uma UVR válida, então recebe 201 com endereço, cidade e coordenadas corretas.
- [ ] CA-02 — Dado um nome já usado, quando cria ou edita com ele, então recebe 409 (RN-19).
- [ ] CA-03 — Dado um CEP com hífen, quando cria, então ele é gravado com 8 dígitos (D-17); CEP com outra quantidade de dígitos recebe 422.
- [ ] CA-04 — Dado coordenadas fora da faixa ou campos obrigatórios ausentes, então recebe 422; cidade inexistente, 404.
- [ ] CA-05 — Dado várias UVRs, quando o Admin lista, então recebe a página certa, por nome, com o filtro `active`.
- [ ] CA-06 — Dado um Gestor com vínculos, quando lista e consulta, então vê só as vinculadas; UVR não vinculada dá 403; sem vínculo, lista vazia (RN-01, D-18).
- [ ] CA-07 — Dado um Gestor, quando tenta criar, editar, desativar ou reativar, então recebe 403.
- [ ] CA-08 — Dado uma UVR, quando é desativada e reativada, então `active` muda e os vínculos continuam (RN-03, RN-06).
- [ ] CA-09 — Dado a função de escopo, então segue a regra do passo 6 para Admin, Gestor com e sem vínculos, filtro com id fora do escopo e id inexistente.
- [ ] Todos os testes da seção 8 passam.
- [ ] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [ ] Endpoints aparecem corretos na documentação OpenAPI, na tag "UVRs", com o esquema Bearer e os erros documentados (D-33).

## 8. Testes

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | unidade | Normalização do CEP | `01001-000` → `01001000`; formatos errados recusados | CA-03 |
| T-02 | integração | Migração | tabelas, restrições e tipo geométrico criados | seção 6 |
| T-03 | API | Criar UVR válida | 201; ponto gravado em SRID 4326 | CA-01 |
| T-04 | API | Criar e editar com nome repetido | 409 | CA-02 |
| T-05 | API | Validações e cidade inexistente | 422; 404 | CA-03, CA-04 |
| T-06 | API | Listar como Admin com paginação e filtro | ordem por nome; `total` certo | CA-05 |
| T-07 | API | Listar e consultar como Gestor (com e sem vínculo) | só vinculadas; 403; lista vazia | CA-06 |
| T-08 | API | Gestor criando, editando, desativando, reativando | 403 | CA-07 |
| T-09 | API | Editar campos e endereço | 200 com os dados novos | seção 4 |
| T-10 | API | Desativar e reativar com vínculos existentes | `active` alterna; vínculos mantidos | CA-08 |
| T-11 | integração | Função de escopo nos cinco casos | resultado do passo 6 | CA-09 |
| T-12 | API | Id inexistente em consulta, edição e ativação | 404 | seção 4 |
| T-13 | API | OpenAPI | tag, Bearer e erros documentados | D-33 |

## 9. Dependências técnicas

- GeoAlchemy2 (já no projeto) para o tipo geométrico.
- Nenhuma variável de ambiente nova.

## 10. Pendências

- Confirmar os caminhos, os campos (incluindo `state_code` na cidade) e as mensagens propostos, que seguem D-01, D-02 e D-05 mas não têm fonte própria.
