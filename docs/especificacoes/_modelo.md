<!--
Modelo de especificação. Para criar uma nova:
1. Copie este arquivo para docs/especificacoes/RF-XX-nome-curto.md (XX = número do RF em docs/requisitos/requisitos.md).
2. Preencha todas as seções. Seção que não se aplica fica com "Não se aplica." e o motivo, nunca vazia.
3. Toda regra, valor, mensagem e fluxo deve vir do documento de requisitos ou de uma decisão registrada.
   O que faltar vai para "Pendências" e vira pergunta; não invente.
4. Apague este comentário.
-->

# RF-XX — Nome do requisito

| Campo | Valor |
|---|---|
| Status | Rascunho \| Aprovada \| Em desenvolvimento \| Concluída |
| Requisito | RF-XX |
| Regras de negócio | RN-XX, RN-YY |
| Requisitos não funcionais | RNF-XX |
| Depende de | RF-XX (o que precisa estar pronto antes) ou "Nenhum" |
| Branch | `feat/RF-XX-nome-curto` |
| PR | link do PR (quando aberto) |

## 1. Objetivo

O que este requisito entrega e para quem, em 2 a 4 frases.

## 2. Escopo

**Inclui:**
- ...

**Não inclui:**
- ... (o que fica para outro RF, citando qual)

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Admin | ... | ... |
| Gestor | ... | ... |
| Dispositivo | ... | ... |

## 4. Contrato da API

Repita o bloco abaixo para cada endpoint.

### `MÉTODO /api/v1/caminho`

- **Autenticação:** access token do usuário \| token do dispositivo \| nenhuma
- **Parâmetros de caminho e de consulta:**

| Nome | Tipo | Obrigatório | Regras |
|---|---|---|---|
| ... | ... | ... | ... |

- **Corpo da requisição:**

```json
{}
```

- **Resposta de sucesso:** `200` (ou o código certo)

```json
{}
```

- **Erros:**

| Código HTTP | Quando | Corpo |
|---|---|---|
| 400/422 | ... | ... |
| 401 | ... | ... |
| 403 | ... | ... |
| 404 | ... | ... |

## 5. Regras e comportamento

Passo a passo do que o backend faz, citando a RN de cada regra.

1. ...
2. ...

## 6. Dados

- **Tabelas lidas:** ...
- **Tabelas gravadas:** ...
- **Migração necessária:** sim/não; o que muda no esquema. Se mudar, atualizar `docs/banco-de-dados/modelo_er.drawio` e `modelo_er.svg`.
- **Índices:** ...

## 7. Critérios de pronto

O RF está concluído quando todos os itens forem verdadeiros:

- [ ] CA-01 — Dado ..., quando ..., então ...
- [ ] CA-02 — Dado ..., quando ..., então ...
- [ ] Todos os testes da seção 8 passam.
- [ ] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [ ] Endpoints aparecem corretos na documentação OpenAPI.

## 8. Testes

Lista que guia o TDD: cada teste é escrito antes do código, na ordem da tabela. Cada critério de pronto tem ao menos um teste.

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | unidade \| integração \| API | ... | ... | CA-01, RN-XX |
| T-02 | ... | ... | ... | ... |

- **Unidade:** regras puras, sem banco.
- **Integração:** repositórios e consultas num PostGIS real em container (RNF-14).
- **API:** endpoint de ponta a ponta com httpx, cobrindo sucesso, validação e permissão.

## 9. Dependências técnicas

Bibliotecas, configurações e variáveis de ambiente usadas por este RF. Dependência que ainda não está no projeto precisa de aprovação antes de ser instalada.

- ...

## 10. Pendências

Dúvidas e lacunas encontradas ao escrever a spec. Enquanto houver pendência, o status não pode ser "Aprovada".

- ...
