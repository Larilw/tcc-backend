# RF-04 — Criar o primeiro Admin

| Campo | Valor |
|---|---|
| Status | Rascunho |
| Requisito | RF-04 |
| Regras de negócio | RN-04, RN-20 |
| Requisitos não funcionais | RNF-07, RNF-09 |
| Depende de | RF-01 |
| Branch | `feat/RF-04-criar-admin` |
| PR | — |

## 1. Objetivo

Dar um jeito de criar o primeiro Admin numa instalação nova, já que só o Admin cria usuários pela API (RN-02). É um comando de linha que roda no servidor e só funciona quando não há nenhum Admin ativo (RN-20), o que também serve para recuperar o acesso.

## 2. Escopo

**Inclui:**
- Comando `python -m app.cli create-admin`, que pede nome, e-mail e senha.
- Validações de e-mail (D-09), senha (RNF-07) e unicidade do e-mail.

**Não inclui:**
- Criar usuários pela API (RF-05).
- Endpoint HTTP: não há.

## 3. Atores e permissões

| Ator | Pode | Resultado sem permissão |
|---|---|---|
| Quem opera o servidor | Rodar o comando | Recusado se já existe Admin ativo (RN-20) |
| Admin, Gestor, Dispositivo | Nada pela API | — |

## 4. Contrato da API

Não se aplica: o RF é um comando de linha, sem endpoint. O contrato do comando é:

- **Chamada:** `python -m app.cli create-admin`
- **Entrada:** pergunta "Nome", "E-mail" e "Senha", nessa ordem; a senha é lida sem eco no terminal.
- **Saída de sucesso:** mensagem "Admin criado: <e-mail>" e código de saída 0.
- **Saídas de erro** (código de saída 1, nada é gravado):

| Quando | Mensagem |
|---|---|
| Já existe Admin ativo (RN-20) | "Já existe um Admin ativo" |
| E-mail inválido (D-09) | "E-mail inválido" |
| E-mail já cadastrado (RF-05) | "E-mail já cadastrado" |
| Senha com menos de 8 caracteres (RNF-07) | "A senha deve ter no mínimo 8 caracteres" |
| Nome vazio ou com mais de 120 caracteres (modelo ER) | "Nome inválido" |

## 5. Regras e comportamento

1. Antes de pedir os dados, confere se existe `app_user` com `role = admin` e `active = true`. Se existir, encerra com erro (RN-20).
2. Lê nome, e-mail e senha. Normaliza o e-mail em minúsculas e valida o formato (D-09).
3. Valida a senha (RNF-07) e a unicidade do e-mail, inclusive contra usuários inativos.
4. Grava o usuário com `role = admin`, `active = true` e a senha em hash Argon2id (RNF-07).
5. A lógica fica numa função que recebe os dados e a sessão, para ser testada sem terminal; o comando só lê a entrada e chama essa função.

## 6. Dados

- **Tabelas lidas:** `app_user`.
- **Tabelas gravadas:** `app_user`.
- **Migração necessária:** não (tabela criada no RF-01).
- **Índices:** os do RF-01.

## 7. Critérios de pronto

- [ ] CA-01 — Dado um banco sem Admin ativo, quando roda o comando com dados válidos, então cria um Admin ativo que consegue fazer login (RF-01).
- [ ] CA-02 — Dado um Admin ativo, quando roda o comando, então recebe "Já existe um Admin ativo", código 1, e nada é gravado (RN-20).
- [ ] CA-03 — Dado só Admins inativos, quando roda o comando, então consegue criar um novo Admin (RN-20).
- [ ] CA-04 — Dado e-mail inválido, e-mail já cadastrado, senha curta ou nome inválido, quando roda o comando, então recebe a mensagem correspondente e código 1.
- [ ] CA-05 — Dado e-mail com maiúsculas, quando cria, então ele é gravado em minúsculas (D-09).
- [ ] Todos os testes da seção 8 passam.
- [ ] Lint (Ruff) sem erros e cobertura total ≥ 80% (RNF-15, RNF-16).
- [ ] Não se aplica a documentação OpenAPI: o RF não tem endpoint.

## 8. Testes

| ID | Tipo | Cenário | Resultado esperado | Cobre |
|---|---|---|---|---|
| T-01 | integração | Função de criação num banco vazio | Admin ativo com hash Argon2id | CA-01 |
| T-02 | integração | Função com Admin ativo existente | erro "Já existe um Admin ativo"; nada gravado | CA-02 |
| T-03 | integração | Função com só Admins inativos | cria | CA-03 |
| T-04 | integração | E-mail inválido, duplicado, senha curta, nome inválido | erro correspondente; nada gravado | CA-04 |
| T-05 | integração | E-mail com maiúsculas | gravado em minúsculas | CA-05 |
| T-06 | integração | Comando com entrada simulada | saída "Admin criado: ..." e código 0; com Admin ativo, código 1 | CA-01, CA-02 |
| T-07 | API | Login com o Admin criado | 200 | CA-01 |

## 9. Dependências técnicas

- Nenhuma dependência nova: o comando usa `argparse` e `getpass` da biblioteca padrão.
- Usa a `DATABASE_URL` do ambiente (RNF-09).

## 10. Pendências

- Confirmar o texto das mensagens propostas, que não têm fonte própria.
