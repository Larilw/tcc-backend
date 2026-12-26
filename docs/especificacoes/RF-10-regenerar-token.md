# RF-10 — Regenerar token do dispositivo

| Campo | Valor |
|---|---|
| Status | Rascunho |
| Requisito | RF-10 |
| Regras de negócio | RN-02, RN-07 |
| Requisitos não funcionais | RNF-08 |
| Depende de | RF-09 |
| Branch | `feat/RF-10-regenerar-token` |
| PR | — |

## 1. Objetivo

Permitir que o Admin gere um novo token para um dispositivo, por exemplo quando o token vazou ou o equipamento foi reinstalado. O token anterior deixa de valer na hora, e o novo é mostrado uma única vez (RN-07).

## 2. Escopo

**Inclui:**
- `POST /api/v1/devices/{id}/token`.

**Não inclui:**
- Cadastro (RF-09) e manutenção do dispositivo (RF-11).

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Admin | Regenerar o token de qualquer dispositivo (RN-02) | — |
| Gestor | Nada | 403 (D-05) |
| Dispositivo | Nada | 401 |

## 4. Contrato da API

### `POST /api/v1/devices/{id}/token`

- **Autenticação:** access token de Admin.
- **Corpo:** nenhum.
- **Resposta de sucesso:** `200`

```json
{ "token": "<novo token opaco>" }
```

- **Erros:**

| Código HTTP | Quando | Corpo |
|---|---|---|
| 401 | Sem token válido | `{"detail": "Não autenticado"}` |
| 403 | Chamada por Gestor | `{"detail": "Acesso negado"}` |
| 404 | Dispositivo inexistente | `{"detail": "Dispositivo não encontrado"}` |

## 5. Regras e comportamento

1. Gera um novo token com `secrets.token_urlsafe(32)` e substitui o `token_hash` pelo SHA-256 dele (RNF-08, D-13).
2. O token anterior deixa de valer a partir do commit: um lote enviado com ele recebe 401 (RN-07, RF-13).
3. Funciona com o dispositivo ativo ou inativo; o estado não muda (D-37). Se estiver inativo, o novo token passa a valer quando ele for reativado (D-20, RF-11).

## 6. Dados

- **Tabelas lidas:** `device`.
- **Tabelas gravadas:** `device` (`token_hash`).
- **Migração necessária:** não.
- **Índices:** os do RF-09.

## 7. Critérios de pronto

- [ ] CA-01 — Dado um dispositivo, quando o Admin regenera o token, então recebe 200 com o novo token, e só o hash dele fica gravado.
- [ ] CA-02 — Dado o token anterior, quando o dispositivo autentica com ele (função de autenticação do dispositivo), então é recusado; com o novo, é aceito (RN-07).
- [ ] CA-03 — Dado um dispositivo inativo, quando regenera, então recebe 200 e o dispositivo continua inativo.
- [ ] CA-04 — Dado um id inexistente, então recebe 404; Gestor, 403; sem token, 401.
- [ ] Todos os testes da seção 8 passam.
- [ ] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [ ] Endpoint aparece correto na documentação OpenAPI, na tag "Dispositivos", com o esquema Bearer e os erros documentados (D-33).

## 8. Testes

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | API | Regenerar token | 200; hash novo = SHA-256 do token devolvido | CA-01 |
| T-02 | integração | Busca do dispositivo pelo hash do token antigo e do novo | antigo não acha; novo acha | CA-02 |
| T-03 | API | Regenerar com dispositivo inativo | 200; `active` continua falso | CA-03 |
| T-04 | API | Id inexistente; Gestor; sem token | 404; 403; 401 | CA-04 |
| T-05 | API | OpenAPI | rota, Bearer e erros documentados | D-33 |

## 9. Dependências técnicas

- Nenhuma dependência nova.
- A busca do dispositivo pelo hash do token (usada no CA-02) é uma função compartilhada com o RF-13.

## 10. Pendências

- Confirmar o caminho, o campo e as mensagens propostos, que seguem D-01, D-02 e D-05 mas não têm fonte própria.
