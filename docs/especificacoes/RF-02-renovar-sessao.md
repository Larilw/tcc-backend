# RF-02 — Renovar sessão

| Campo | Valor |
|---|---|
| Status | Rascunho |
| Requisito | RF-02 |
| Regras de negócio | RN-04, RN-05 |
| Requisitos não funcionais | RNF-06, RNF-09 |
| Depende de | RF-01 |
| Branch | `feat/RF-02-renovar-sessao` |
| PR | — |

## 1. Objetivo

Permitir que o frontend troque um refresh token válido por um novo par de tokens sem pedir a senha de novo. O refresh token usado é revogado (rotação), e o reuso de um token revogado derruba todas as sessões do usuário.

## 2. Escopo

**Inclui:**
- `POST /api/v1/auth/refresh` com rotação (RN-05).
- Detecção de reuso de token revogado, com revogação de todas as sessões (D-10).

**Não inclui:**
- Logout (RF-03).
- Revogação por desativação do usuário (RF-05, RN-04).

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Admin | Renovar a própria sessão | — |
| Gestor | Renovar a própria sessão | — |
| Dispositivo | Nada | 401 (token de dispositivo não é refresh token) |

## 4. Contrato da API

### `POST /api/v1/auth/refresh`

- **Autenticação:** nenhuma (o refresh token vai no corpo)
- **Parâmetros:** nenhum.
- **Corpo da requisição:**

```json
{ "refresh_token": "<token opaco>" }
```

- **Resposta de sucesso:** `200`

```json
{ "access_token": "<jwt>", "refresh_token": "<novo token opaco>", "token_type": "bearer" }
```

- **Erros:**

| Código HTTP | Quando | Corpo |
|---|---|---|
| 401 | Token inexistente, expirado, revogado ou de usuário inativo | `{"detail": "Sessão inválida"}` |
| 422 | Corpo fora do formato | validação padrão do FastAPI |

## 5. Regras e comportamento

1. Calcula o SHA-256 do token recebido e busca em `refresh_token` (D-13). Não achou: 401.
2. Token já revogado (`revoked_at` preenchido): revoga todos os refresh tokens ainda ativos do usuário e responde 401 (D-10).
3. Token expirado (`expires_at` ≤ agora): 401.
4. Usuário inativo: 401 (RN-04).
5. Válido: marca o token usado com `revoked_at` = agora, emite novo access token (como no RF-01) e novo refresh token, gravado como hash com nova validade (RN-05, RNF-06).
6. Os passos 5 acontecem na mesma transação: duas renovações simultâneas com o mesmo token não podem gerar dois pares válidos (uma delas cai no passo 2).

## 6. Dados

- **Tabelas lidas:** `refresh_token`, `app_user`.
- **Tabelas gravadas:** `refresh_token`.
- **Migração necessária:** não (tabela criada no RF-01).
- **Índices:** `refresh_token.token_hash` único (RF-01); índice em `refresh_token.app_user_id`.

## 7. Critérios de pronto

- [ ] CA-01 — Dado um refresh token válido, quando renova, então recebe 200 com novo par, e o token usado fica revogado (RN-05).
- [ ] CA-02 — Dado um refresh token já usado, quando é reapresentado, então recebe 401 e todos os refresh tokens ativos do usuário ficam revogados (D-10).
- [ ] CA-03 — Dado um refresh token expirado ou inexistente, quando renova, então recebe 401.
- [ ] CA-04 — Dado um usuário inativo com refresh token não revogado, quando renova, então recebe 401 (RN-04).
- [ ] CA-05 — Dado duas renovações simultâneas com o mesmo token, então só uma recebe 200.
- [ ] Todos os testes da seção 8 passam.
- [ ] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [ ] Endpoint aparece correto na documentação OpenAPI, na tag "Autenticação", com os erros documentados (D-33).

## 8. Testes

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | API | Renovação com token válido | 200; novo par; antigo com `revoked_at` | CA-01 |
| T-02 | API | Novo refresh funciona numa segunda renovação | 200 | CA-01 |
| T-03 | API | Reuso do token antigo, com outra sessão ativa do usuário | 401; todas as sessões revogadas | CA-02 |
| T-04 | API | Token expirado (relógio controlado) | 401 | CA-03 |
| T-05 | API | Token inexistente | 401 | CA-03 |
| T-06 | API | Usuário inativo | 401 | CA-04 |
| T-07 | integração | Duas renovações concorrentes do mesmo token | uma 200, outra 401 | CA-05 |
| T-08 | API | Corpo inválido | 422 | seção 4 |
| T-09 | API | OpenAPI | rota e respostas documentadas | D-33 |

## 9. Dependências técnicas

- Nenhuma dependência nova. Usa `REFRESH_TOKEN_DAYS` e `ACCESS_TOKEN_MINUTES` (RF-01).

## 10. Pendências

- Confirmar o caminho, os campos e a mensagem "Sessão inválida" propostos, que seguem D-01, D-02 e D-05 mas não têm fonte própria.
