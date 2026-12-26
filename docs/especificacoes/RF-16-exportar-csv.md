# RF-16 — Exportar coletas em CSV

| Campo | Valor |
|---|---|
| Status | Rascunho |
| Requisito | RF-16 |
| Regras de negócio | RN-01, RN-12, RN-13, RN-14, RN-15, RN-16 |
| Requisitos não funcionais | RNF-11 |
| Depende de | RF-15 |
| Branch | `feat/RF-16-exportar-csv` |
| PR | — |

## 1. Objetivo

Exportar em CSV as coletas `success` e `issue` com os mesmos filtros da lista (RF-15), sem paginação, num formato que abra direto no Excel em português (D-27).

## 2. Escopo

**Inclui:**
- `GET /api/v1/collections/export.csv`.

**Não inclui:**
- PDF do mapa e das estatísticas (frontend, seção 1 dos requisitos).
- Posição bruta e versões divergentes (RN-21, RN-22).

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Admin | Exportar coletas de qualquer UVR (RN-01) | — |
| Gestor | Exportar coletas das UVRs vinculadas; sem vínculo, só o cabeçalho (RN-01) | 403 ao filtrar UVR não vinculada |
| Dispositivo | Nada | 401 |

## 4. Contrato da API

### `GET /api/v1/collections/export.csv`

- **Autenticação:** access token do usuário.
- **Parâmetros de consulta:** os filtros comuns do RF-14 (`date_from`, `date_to`, `uvr_ids`); sem paginação.
- **Resposta de sucesso:** `200`, `Content-Type: text/csv; charset=utf-8`, `Content-Disposition: attachment; filename="coletas_<date_from>_<date_to>.csv"`.

Conteúdo (D-27): UTF-8 com BOM, separador `;`, uma linha de cabeçalho em português e uma linha por coleta, na ordem da lista do RF-15. Colunas, na ordem do RF-16:

| Coluna (cabeçalho) | Conteúdo |
|---|---|
| `id` | UUID da coleta |
| `uvr` | nome da UVR do turno (D-26) |
| `dispositivo` | identificador do dispositivo (D-26) |
| `turno` | UUID do turno |
| `tipo` | `success` ou `issue`, em inglês (D-36) |
| `registrado_em` | `recorded_at` no fuso do RNF-11; vazio se nulo |
| `horario_confirmado` | `sim` ou `não` (RN-12) |
| `latitude` | da `position`; vazio se sem posição (RN-15) |
| `longitude` | da `position`; vazio se sem posição (RN-15) |
| `velocidade` | `speed`; vazio se nulo (RN-16) |
| `hdop` | `hdop`; vazio se nulo (RN-16) |
| `recebido_em` | `received_at` no fuso do RNF-11 |

- **Erros:** os mesmos do RF-14 (401, 403, 404, 422), em JSON.

## 5. Regras e comportamento

1. Filtros, escopo, período, tipos e ordem iguais aos do RF-15 (RN-01, RN-13, RN-14, D-26).
2. Datas no fuso `TIMEZONE` (RNF-11, D-27), no formato `AAAA-MM-DD HH:MM:SS`, sem fuso (D-36). Números com vírgula decimal (D-36).
3. O arquivo é gerado em fluxo (streaming), sem carregar todas as linhas na memória, porque não há limite de período (D-30).
4. Campos com `;`, aspas ou quebra de linha (ex.: nome da UVR) vão entre aspas, como no padrão CSV.

## 6. Dados

- **Tabelas lidas:** as do RF-15.
- **Tabelas gravadas:** nenhuma.
- **Migração necessária:** não.
- **Índices:** os do RF-13.

## 7. Critérios de pronto

- [ ] CA-01 — Dado coletas filtradas, quando exporta, então recebe um CSV com BOM, separador `;`, o cabeçalho em português e as 12 colunas na ordem do RF-16 (D-27).
- [ ] CA-02 — Dado os mesmos filtros, então as linhas são as mesmas coletas e na mesma ordem da lista do RF-15, sem paginação.
- [ ] CA-03 — Dado coleta sem horário confirmado ou sem posição, então `registrado_em`, `latitude` e `longitude` ficam vazios e `horario_confirmado` = `não` (RN-12, RN-15).
- [ ] CA-04 — Dado horários em UTC, então as datas saem no fuso configurado e no formato `AAAA-MM-DD HH:MM:SS`, e os números com vírgula decimal (RNF-11, D-36).
- [ ] CA-05 — Dado um nome de UVR com `;`, então o CSV continua com 12 colunas por linha.
- [ ] CA-06 — Dado um Gestor, então só exporta as UVRs vinculadas; filtrar outra dá 403 (RN-01); sem token, 401; datas inválidas, 422.
- [ ] Todos os testes da seção 8 passam.
- [ ] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [ ] Endpoint aparece correto na documentação OpenAPI, na tag "Consultas", com o tipo `text/csv`, o esquema Bearer e os erros documentados (D-33).

## 8. Testes

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | unidade | Formatação de uma linha (valores cheios e nulos) | colunas, vazios, `sim`/`não`, fuso, formato da data, vírgula decimal | CA-03, CA-04 |
| T-02 | API | Exportar período com coletas | BOM, `;`, cabeçalho e colunas na ordem | CA-01 |
| T-03 | API | Comparar com a lista do RF-15 | mesmas coletas e ordem | CA-02 |
| T-04 | API | Nome de UVR com `;` | linha com 12 colunas ao ler com o módulo `csv` | CA-05 |
| T-05 | API | Gestor; filtro não vinculado; sem token; datas inválidas | escopo; 403; 401; 422 | CA-06 |
| T-06 | API | OpenAPI | rota com `text/csv` e erros documentados | D-33 |

## 9. Dependências técnicas

- Nenhuma dependência nova (módulo `csv` da biblioteca padrão e `StreamingResponse` do FastAPI).
- Usa `TIMEZONE` (RF-14).

## 10. Pendências

- Confirmar o caminho, o nome do arquivo e os cabeçalhos propostos, que seguem D-27 mas não têm fonte própria.
