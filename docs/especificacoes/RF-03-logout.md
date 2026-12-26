# RF-03 — Logout

| Campo | Valor |
|---|---|
| Status | Rascunho |
| Requisito | RF-03 |
| Regras de negócio | RN-05 |
| Requisitos não funcionais | RNF-06 |
| Depende de | RF-01 |
| Branch | `feat/RF-03-logout` |
| PR | — |

## 1. Objetivo

Permitir que o usuário encerre a sessão revogando o próprio refresh token, para que ele não possa mais ser renovado.

## 2. Escopo

**Inclui:**
- `POST /api/v1/auth/logout`, idempotente (D-11).

**Não inclui:**
- Revogar o access token: ele expira sozinho (RNF-06).
- Encerrar todas as sessões do usuário (só acontece no reuso, RF-02, e na desativação, RF-05).

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Admin | Revogar o próprio refresh token | — |
| Gestor | Revogar o próprio refresh token | — |
| Dispositivo | Nada | — (a chamada não tem efeito sobre o dispositivo) |

## 4. Contrato da API

### `POST /api/v1/auth/logout`

- **Autenticação:** nenhuma; o refresh token vai no corpo e o access token não é exigido (D-11).
- **Parâmetros:** nenhum.
- **Corpo da requisição:**

```json
{ "refresh_token": "<token opaco>" }
```

- **Resposta de sucesso:** `204`, sem corpo.
- **Erros:**

| Código HTTP | Quando | Corpo |
|---|---|---|
| 422 | Corpo fora do formato | validação padrão do FastAPI |

## 5. Regras e comportamento

1. Calcula o SHA-256 do token e busca em `refresh_token` (D-13).
2. Achou e não está revogado: grava `revoked_at` = agora.
3. Não achou, já revogado ou expirado: não faz nada e responde 204 do mesmo jeito (D-11). Não dispara a revogação geral do RF-02.

## 6. Dados

- **Tabelas lidas:** `refresh_token`.
- **Tabelas gravadas:** `refresh_token`.
- **Migração necessária:** não.
- **Índices:** os do RF-01.

## 7. Critérios de pronto

- [ ] CA-01 — Dado um refresh token válido, quando faz logout, então recebe 204 e o token não renova mais (RF-02 devolve 401).
- [ ] CA-02 — Dado um token inexistente, já revogado ou expirado, quando faz logout, então recebe 204 e nada muda.
- [ ] CA-03 — Dado um logout sem access token, então funciona (D-11).
- [ ] CA-04 — Dado outra sessão ativa do mesmo usuário, quando faz logout de uma, então a outra continua válida.
- [ ] Todos os testes da seção 8 passam.
- [ ] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [ ] Endpoint aparece correto na documentação OpenAPI, na tag "Autenticação", com os erros documentados (D-33).

## 8. Testes

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | API | Logout com token válido, sem access token | 204; `revoked_at` preenchido | CA-01, CA-03 |
| T-02 | API | Renovar com o token após o logout | 401 | CA-01 |
| T-03 | API | Logout com token inexistente, revogado e expirado | 204; nenhuma alteração | CA-02 |
| T-04 | API | Logout de uma sessão com outra ativa | a outra renova com 200 | CA-04 |
| T-05 | API | Corpo inválido | 422 | seção 4 |
| T-06 | API | OpenAPI | rota documentada com 204 e 422 | D-33 |

## 9. Dependências técnicas

- Nenhuma dependência nova.

## 10. Pendências

- Confirmar o caminho e o campo `refresh_token` propostos, que seguem D-02 mas não têm fonte própria.
