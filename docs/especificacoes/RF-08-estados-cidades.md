# RF-08 — Consultar estados e cidades

| Campo | Valor |
|---|---|
| Status | Rascunho |
| Requisito | RF-08 |
| Regras de negócio | Nenhuma |
| Requisitos não funcionais | RNF-04, RNF-10 |
| Depende de | RF-01 |
| Branch | `feat/RF-08-estados-cidades` |
| PR | — |

## 1. Objetivo

Oferecer a lista de UFs e de cidades de cada UF, para o frontend preencher o endereço da UVR (RF-07). Os dados vêm de um arquivo estático do IBGE carregado por migração (RNF-10).

## 2. Escopo

**Inclui:**
- Arquivo estático do IBGE versionado no repositório, com as 27 UFs e todos os municípios (RNF-10).
- Migração que cria `state` e `city` e carrega o arquivo.
- `GET /api/v1/states` e `GET /api/v1/states/{code}/cities`.

**Não inclui:**
- Atualização automática da lista do IBGE.
- Uso da cidade no endereço (RF-07).

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Admin | Listar UFs e cidades | — |
| Gestor | Listar UFs e cidades (RF-08: usuários autenticados) | — |
| Dispositivo | Nada | 401 |

## 4. Contrato da API

### `GET /api/v1/states`

- **Autenticação:** access token do usuário.
- **Sucesso:** `200`, ordenado por nome, sem paginação:

```json
{ "items": [ { "id": 12, "code": "AC", "name": "Acre" } ] }
```

- **Erros:** 401.

### `GET /api/v1/states/{code}/cities`

| Nome | Tipo | Obrigatório | Regras |
|---|---|---|---|
| code | texto (caminho) | sim | sigla da UF com 2 letras |

- **Autenticação:** access token do usuário.
- **Sucesso:** `200`, lista completa ordenada por nome, sem paginação (D-19):

```json
{ "items": [ { "id": 3550308, "name": "São Paulo" } ] }
```

- **Erros:** 401; 404 UF inexistente `{"detail": "UF não encontrada"}`.

## 5. Regras e comportamento

1. A migração cria `state` (`code` único) e `city` (com `state_id`) e insere todos os registros do arquivo do IBGE (RNF-10). O downgrade remove as tabelas.
2. Os ids de `state` e `city` são os códigos do IBGE (D-35). O modelo ER define `id SERIAL`; os valores inseridos são os do IBGE e a sequência é ajustada depois da carga.
3. A sigla do caminho é comparada sem diferenciar maiúsculas de minúsculas.
4. A ordenação por nome segue a do banco para português (acentos ordenados junto com a letra base).

## 6. Dados

- **Tabelas lidas:** `state`, `city`.
- **Tabelas gravadas:** `state`, `city` (só pela migração).
- **Migração necessária:** sim; cria e carrega `state` e `city`.
- **Índices:** `state.code` único; índice em `city.state_id`.

## 7. Critérios de pronto

- [ ] CA-01 — Dado o banco migrado, então existem 27 UFs e o número de cidades é igual ao de linhas do arquivo do IBGE (RNF-10).
- [ ] CA-02 — Dado um usuário autenticado, quando lista as UFs, então recebe as 27, por nome.
- [ ] CA-03 — Dado uma UF existente (em maiúsculas ou minúsculas), quando lista as cidades, então recebe todas as cidades dela, por nome, sem paginação (D-19).
- [ ] CA-04 — Dado uma sigla inexistente, então recebe 404.
- [ ] CA-05 — Dado uma chamada sem token, então recebe 401.
- [ ] Todos os testes da seção 8 passam.
- [ ] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [ ] Endpoints aparecem corretos na documentação OpenAPI, na tag "Localidades", com o esquema Bearer e os erros documentados (D-33).

## 8. Testes

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | integração | Migração com carga | 27 UFs; total de cidades igual ao arquivo; cada cidade com UF válida | CA-01 |
| T-02 | integração | Downgrade da migração | tabelas removidas | seção 5 |
| T-03 | API | Listar UFs | 27 itens por nome | CA-02 |
| T-04 | API | Cidades de `SP` e de `sp` | mesma lista completa, por nome | CA-03 |
| T-05 | API | UF inexistente | 404 | CA-04 |
| T-06 | API | Sem token | 401 | CA-05 |
| T-07 | API | OpenAPI | tag, Bearer e erros documentados | D-33 |

## 9. Dependências técnicas

- Nenhuma dependência nova: o arquivo é lido com a biblioteca padrão dentro da migração.
- O arquivo do IBGE é um CSV `id;nome;uf`, obtido uma vez da API pública de localidades do IBGE, com a data de extração no cabeçalho, e versionado em `migrations/data/` (D-35).

## 10. Pendências

- Confirmar os caminhos e os campos propostos, que seguem D-02 mas não têm fonte própria.
