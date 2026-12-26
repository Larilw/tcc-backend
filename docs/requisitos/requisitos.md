# Requisitos do backend

Requisitos da API do sistema de monitoramento de coleta seletiva: funcionais (RF), não funcionais (RNF) e regras de negócio (RN).

Fontes: `docs/arquitetura/arquitetura_geral.svg`, `docs/arquitetura/diagrama_fluxos.svg`, `docs/casos-de-uso/caso_de_uso.svg`, `docs/banco-de-dados/modelo_er.drawio` e as decisões tomadas com a responsável pelo projeto em 26/12/2026 (registradas na seção 7; as decisões de contrato e comportamento têm ID `D-XX` e são citadas nas specs).

Cada requisito terá uma especificação própria em `docs/especificacoes/RF-XX-nome-curto.md`, com o detalhamento, os critérios de pronto e os testes.

---

## 1. Escopo

Este documento cobre **só o backend** (API REST em FastAPI + PostgreSQL/PostGIS). O dispositivo embarcado e o frontend aparecem apenas como premissas externas (seção 2).

O backend:
- recebe os lotes de turnos e coletas enviados pelos dispositivos;
- autentica os usuários da plataforma e controla o acesso por papel e UVR;
- mantém os cadastros de usuários, UVRs e dispositivos;
- fornece as consultas para relatórios, mapa de calor e rotas, e a exportação CSV das coletas.

Fora do escopo do backend:
- geração de PDF do mapa de calor e das estatísticas (fica com o frontend);
- software do dispositivo (leitura de GPS e botões, fila local, sincronização);
- telas do frontend;
- escolha do provedor de nuvem.

## 2. Premissas externas

### 2.1 Dispositivo (Raspberry Pi ou TV box Linux)
- Ligar o dispositivo abre um turno; o Pi gera o UUID do turno.
- O Pi grava pontos GPS periódicos e coletas (botões "OK" e "problema"), cada um com um UUID gerado no Pi.
- Sem sinal de GPS, a coleta vai sem posição. Sem relógio acertado pelo GPS, a coleta vai com `recorded_at` nulo.
- O Pi envia os itens pendentes em lotes quando há Wi-Fi, com o token do dispositivo, e só apaga da fila os IDs que a API confirmou como salvos.
- O Pi não envia evento de desligamento: o fim do turno é o horário do último ponto gravado.

### 2.2 Frontend (Next.js)
- Guarda os tokens do usuário e é a única ligação da interface com o backend.
- Gera os PDFs do mapa de calor e das estatísticas a partir dos dados da API.

## 3. Atores e papéis

| Ator | Papel no sistema | Acesso |
|---|---|---|
| Admin | `admin` | Cadastros (usuários, UVRs, dispositivos), monitoramento de dispositivos, e mapa e relatórios de **todas** as UVRs. Não tem UVR vinculada. |
| Gestor UVR | `manager` | Mapa, relatórios e exportação **só das UVRs vinculadas a ele** (0 ou N). |
| Dispositivo | autenticado por token próprio | Só o envio de lotes. |
| Coletor | não é usuário da plataforma | Interage só com o dispositivo; o backend não identifica o coletor. |

## 4. Requisitos funcionais

### Autenticação e sessão

**RF-01 Login.** O usuário informa e-mail e senha e recebe um access token (JWT) e um refresh token. Credenciais inválidas ou usuário inativo são recusados, e falhas repetidas bloqueiam o login daquele e-mail por um tempo. O usuário autenticado também consulta os próprios dados (id, nome, e-mail, papel e UVRs vinculadas). Aplica RN-01, RN-04, RN-05, RN-17.

**RF-02 Renovar sessão.** Com um refresh token válido, o usuário recebe um novo par de tokens; o refresh token usado é revogado (rotação). Refresh token expirado, revogado ou de usuário inativo é recusado. Aplica RN-05.

**RF-03 Logout.** O usuário revoga o próprio refresh token.

**RF-04 Criar o primeiro Admin.** Um comando de linha (ex.: `python -m app.cli create-admin`) pede nome, e-mail e senha e cria um usuário `admin`, só quando não existe nenhum Admin ativo. Aplica RN-04, RN-20.

### Usuários (Admin)

**RF-05 Manter usuários.** O Admin cria, lista (paginado), consulta, edita, desativa e reativa usuários com papel `admin` ou `manager`. E-mail é único. O papel é definido na criação e não muda. Aplica RN-02, RN-03, RN-04, RN-18, RN-20.

**RF-06 Vincular gestor a UVRs.** O Admin vincula e desvincula UVRs de um gestor (relação N:N). Só usuários `manager` recebem vínculo; UVR inativa não recebe novo vínculo. Aplica RN-01, RN-06.

### UVRs (Admin)

**RF-07 Manter UVRs.** O Admin cria, lista (paginado), consulta, edita, desativa e reativa UVRs, com nome, endereço (rua, número, complemento, bairro, CEP, cidade) e localização (latitude e longitude informadas no cadastro). O nome é único. Aplica RN-03, RN-06, RN-19.

**RF-08 Consultar estados e cidades.** Usuários autenticados listam as UFs e as cidades de uma UF, para preencher o endereço. Os dados vêm da carga do IBGE (RNF-10).

### Dispositivos (Admin)

**RF-09 Cadastrar dispositivo.** O Admin cadastra um dispositivo com identificador (único), descrição e UVR. O backend gera um token aleatório, devolve-o **uma única vez** na resposta e guarda só o hash. Aplica RN-06, RN-07.

**RF-10 Regenerar token do dispositivo.** O Admin gera um novo token; o anterior deixa de valer na hora. O novo é devolvido uma única vez. Aplica RN-07.

**RF-11 Manter dispositivos.** O Admin lista (paginado), consulta, edita (descrição, UVR), desativa e reativa dispositivos. Trocar a UVR não altera turnos já recebidos. Aplica RN-03, RN-06, RN-10.

**RF-12 Monitorar dispositivos.** O Admin lista os dispositivos com `last_contact_at`, `last_batch_count` e `active`, sem status calculado.

### Recebimento de lotes (Dispositivo)

**RF-13 Receber lote.** O dispositivo envia um lote de coletas (`checkpoint`, `success` ou `issue`), autenticado pelo token no cabeçalho `Authorization: Bearer`. Para cada item, o backend:
- cria o turno na primeira vez que recebe o seu `trip_id` (RN-10);
- grava a coleta, ou a confirma como salva se o UUID já existir (RN-09);
- recusa o item inválido, informando o motivo (RN-08).

A resposta traz os IDs salvos e os IDs recusados com o motivo. Ao final, o backend atualiza `last_contact_at` e `last_batch_count` do dispositivo e recalcula `started_at`/`ended_at` dos turnos afetados (RN-11). Lote de dispositivo inativo ou com token inválido é recusado por inteiro. Aplica RN-07 a RN-12, RN-21, RN-22.

### Consultas (Admin e Gestor)

Todas as consultas aceitam filtro de período e de UVR e respeitam o escopo do papel (RN-01).

**RF-14 Relatório de totais.** Devolve, por dia, o total de coletas `success` e `issue` no período e nas UVRs filtradas. Aplica RN-13, RN-14.

**RF-15 Lista de coletas.** Devolve a lista paginada das coletas `success` e `issue` filtradas, marcando as de horário não confirmado. Aplica RN-13, RN-14.

**RF-16 Exportar coletas em CSV.** Exporta as coletas `success` e `issue` com os mesmos filtros do RF-15, sem paginação, com as colunas: id, UVR, dispositivo, turno, tipo, recorded_at, horário confirmado, latitude, longitude, speed, hdop, received_at. Aplica RN-13, RN-14.

**RF-17 Mapa de calor.** Devolve os pontos (latitude, longitude) das coletas com posição, filtradas por tipo (`success`, `issue` ou ambos), período e UVR. Aplica RN-13, RN-15.

**RF-18 Rotas.** Devolve os turnos do período e das UVRs filtrados, cada um com os seus checkpoints com posição, ordenados por `recorded_at`. Aplica RN-13, RN-15.

## 5. Requisitos não funcionais

### Tecnologia
- **RNF-01** Python 3.15, dependências gerenciadas com pip e `requirements.txt` (versões fixadas).
- **RNF-02** API REST com FastAPI, rotas sob o prefixo `/api/v1` e documentação OpenAPI gerada automaticamente.
- **RNF-03** PostgreSQL com a extensão PostGIS; coordenadas em `GEOMETRY(Point, 4326)`.
- **RNF-04** Acesso a dados assíncrono com SQLAlchemy 2 + asyncpg, tipos geográficos com GeoAlchemy2 e migrações versionadas com Alembic.
- **RNF-05** Empacotamento com Dockerfile da API e `docker-compose` com a API e o PostGIS.

### Segurança
- **RNF-06** Access token JWT com validade de 15 minutos e refresh token com validade de 7 dias, ambos configuráveis por variável de ambiente. Os refresh tokens ficam no banco só como hash, com expiração e revogação.
- **RNF-07** Senhas com no mínimo 8 caracteres, sem regra de composição, guardadas com hash Argon2id.
- **RNF-08** Tokens de dispositivo gerados com fonte aleatória criptográfica e guardados só como hash.
- **RNF-09** Segredos (chave do JWT, URL do banco), origens liberadas no CORS, limites (incluindo os do bloqueio de login, RN-17) e fuso vêm de variáveis de ambiente; nenhum segredo no repositório.

### Dados
- **RNF-10** As tabelas `state` e `city` são carregadas por migração a partir de um arquivo estático do IBGE versionado no repositório (27 UFs e todos os municípios).
- **RNF-11** Agrupamentos "por dia" usam um fuso fixo configurável por variável de ambiente, com padrão `America/Sao_Paulo`.

### Limites
- **RNF-12** Lote com no máximo 1.000 itens (configurável); lote maior é recusado por inteiro com erro de tamanho.
- **RNF-13** Listas paginadas por offset (`page`, `page_size`), com `page_size` padrão 50 e máximo 500; a resposta traz o total de itens.

### Qualidade
- **RNF-14** Desenvolvimento em TDD com pytest (e httpx para a API); testes de integração num PostGIS real em container Docker.
- **RNF-15** Cobertura de testes de no mínimo 80%, verificada com pytest-cov; abaixo disso a execução falha.
- **RNF-16** Lint e formatação com Ruff, aplicando os limites do CLAUDE.md: complexidade ciclomática ≤ 10, aninhamento ≤ 3, parâmetros ≤ 5 e ≤ 50 linhas lógicas por função; ≤ 300 linhas lógicas por arquivo.

## 6. Regras de negócio

**RN-01 Escopo por papel.** O Admin vê dados de todas as UVRs. O Gestor vê só os dados das UVRs vinculadas a ele; filtro por UVR não vinculada é recusado. Gestor sem UVR vinculada consegue entrar e recebe consultas vazias.

**RN-02 Cadastros só pelo Admin.** Usuários, UVRs, vínculos gestor–UVR e dispositivos são mantidos só pelo Admin. O monitoramento de dispositivos também é só do Admin.

**RN-03 Remover é desativar.** Não há exclusão física de usuário, UVR ou dispositivo: remover = `active = false`, e o registro pode ser reativado. O histórico de turnos e coletas continua válido.

**RN-04 Usuário inativo.** Não consegue fazer login, e a desativação revoga todos os refresh tokens dele.

**RN-05 Sessão.** O access token traz o papel do usuário. O refresh token é de uso único: cada renovação revoga o anterior.

**RN-06 UVR inativa.** Continua com o histórico consultável e os dispositivos dela seguem enviando lotes, mas ela não recebe novos dispositivos nem novos gestores.

**RN-07 Dispositivo inativo ou token inválido.** O lote é recusado por inteiro. Regenerar o token invalida o anterior na hora.

**RN-08 Aceite parcial do lote.** Itens válidos são gravados mesmo que outros do mesmo lote sejam inválidos. São recusados, com motivo, os itens com formato inválido e os itens cujo `trip_id` já pertence a outro dispositivo.

**RN-09 Idempotência.** O UUID é gerado no Pi. Item com UUID já salvo não é gravado de novo e volta na lista de IDs salvos, para o Pi poder apagá-lo da fila. Vale para qualquer dispositivo e para UUID repetido no mesmo lote (o primeiro, na ordem do lote, é o gravado). Se o conteúdo for diferente do salvo, aplica-se a RN-21.

**RN-10 UVR do turno.** O turno recebe o dispositivo (pelo token) e a UVR que o dispositivo tem no momento em que o backend recebe o turno pela primeira vez. Trocar a UVR do dispositivo depois não muda turnos já recebidos.

**RN-11 Início e fim do turno.** A cada lote, o backend grava em `started_at` o menor e em `ended_at` o maior `recorded_at` confirmado das coletas do turno (de qualquer tipo). Enquanto o turno não tiver nenhum horário confirmado, os dois ficam nulos.

**RN-12 Horário não confirmado.** Coleta com `recorded_at` nulo significa "horário não confirmado" (o relógio do Pi não estava acertado pelo GPS). O backend guarda `received_at` (hora de chegada ao servidor) em todas as coletas.

**RN-13 Coleta no período.** Uma coleta entra no período pelo `recorded_at`. Se ele for nulo, entra pelo `started_at` do turno; se o turno também não tiver horário, pelo `received_at`. Nas listas e no CSV, essas coletas aparecem marcadas como horário não confirmado.

**RN-14 Tipos nos relatórios.** Relatórios, lista e CSV consideram só `success` e `issue`. Os `checkpoint` são pontos do trajeto e são usados só nas rotas.

**RN-15 Posição.** Coleta sem posição (incluindo a de posição inválida, RN-22) fica fora do mapa de calor e das rotas, mas entra nos totais, na lista e no CSV. Checkpoint sem `recorded_at` fica fora da rota, porque não pode ser ordenado (caso não esperado, já que o GPS fornece posição e horário juntos).

**RN-16 speed e hdop.** São só armazenados e devolvidos nas consultas, sem filtro nem regra.

**RN-17 Bloqueio de login.** As falhas de login são contadas por e-mail (normalizado em minúsculas), inclusive de e-mail que não existe, para não revelar quais contas existem. Com 5 falhas em 15 minutos, o login daquele e-mail fica bloqueado por 15 minutos, mesmo com a senha certa. Um login com sucesso zera as falhas. Os três valores são configuráveis (RNF-09).

**RN-18 Papel fixo.** O papel (`admin` ou `manager`) é definido na criação do usuário e não muda. Para trocar, cria-se outro usuário.

**RN-19 Nome da UVR.** O nome da UVR é único.

**RN-20 Sempre um Admin ativo.** O Admin não pode desativar a si mesmo, e o último Admin ativo não pode ser desativado. O comando de criação do Admin (RF-04) só funciona quando não existe Admin ativo.

**RN-21 UUID com conteúdo divergente.** Quando chega um item com UUID já salvo e conteúdo diferente do salvo (no mesmo lote ou em outro, de qualquer dispositivo), a coleta salva não muda e a versão recebida é guardada em `collection_conflict`, com os dados brutos, o dispositivo que enviou e o `received_at`. O item volta como salvo (RN-09). Esses registros servem só para diagnóstico no banco; não há endpoint para eles.

**RN-22 Posição bruta.** A latitude e a longitude recebidas são sempre guardadas como vieram em `raw_latitude` e `raw_longitude`. A `position` só é preenchida quando as duas existem e estão na faixa (latitude de -90 a 90, longitude de -180 a 180); senão fica nula e a coleta é tratada como sem posição (RN-15). Esses campos servem para diagnosticar o dispositivo; não há endpoint para eles.

## 7. Decisões registradas

Lacunas e conflitos entre as fontes resolvidos em 26/12/2026:

| Tema | Fontes | Decisão |
|---|---|---|
| Marca "horário não confirmado" | fluxos: coleta vai com a marca; ER: só `recorded_at` anulável | `recorded_at` nulo é a marca; ER sem campo novo |
| Admin no mapa e nos relatórios | caso de uso liga só o Gestor | Admin acessa os dados de todas as UVRs |
| Pontos GPS × coletas | fluxos separa; ER tem `collection.type` | Pontos do trajeto são `collection` com `type = checkpoint` |
| Fim do turno | fluxos: horário do último ponto | `ended_at` recalculado a cada lote |
| Início do turno sem relógio | ER: `started_at` obrigatório | `started_at` anulável e recalculado a cada lote |
| Gestor × UVR | ER: `app_user.recycling_unit_id` | Gestor tem 0..N UVRs e a UVR tem 0..N gestores (N:N) |
| Exportação | caso de uso: "Exportar relatório" | Backend: CSV das coletas. Frontend: PDF do mapa e das estatísticas |
| Status do dispositivo | caso de uso: "Monitorar status" | Só os dados brutos do ER |

### 7.1 Decisões de contrato e comportamento

Decisões tomadas na preparação das specs (26/12/2026). As specs citam cada uma pelo ID.

| ID | Tema | Decisão |
|---|---|---|
| D-01 | Erros | Formato padrão do FastAPI, `{"detail": "mensagem"}`; mensagens em português. |
| D-02 | JSON | Campos em snake_case; coordenadas como `latitude` e `longitude`; datas e horas na saída em ISO 8601 UTC. |
| D-03 | Período das consultas | `date_from` e `date_to` obrigatórios, datas (AAAA-MM-DD) inclusivas no fuso do RNF-11. |
| D-04 | Filtro de UVR | `uvr_ids` opcional e repetível; sem ele, valem todas as UVRs que o usuário pode ver (RN-01). |
| D-05 | Status HTTP | 401 sem autenticação válida; 403 sem permissão (papel errado ou UVR não vinculada); 404 recurso inexistente; 409 valor único repetido (e-mail, nome de UVR, identificador de dispositivo) ou operação recusada por regra de negócio (ex.: último Admin, UVR inativa); 422 validação. |
| D-06 | Desativar e reativar | `POST /{id}/deactivate` e `POST /{id}/activate`. |
| D-07 | Listas de cadastro | Ordenadas por nome (dispositivos por identificador), com filtro por `active`; usuários também por papel e dispositivos também por UVR. |
| D-08 | Login | Corpo JSON `{email, password}`; toda falha devolve 401 com a mesma mensagem genérica "E-mail ou senha inválidos". |
| D-09 | E-mail | Formato validado (pacote `email-validator`); gravado e comparado em minúsculas. |
| D-10 | Reuso de refresh token | Refresh token já revogado reapresentado: 401 e revogação de todos os refresh tokens do usuário. |
| D-11 | Logout | Refresh token no corpo, sem exigir access token; idempotente; 204. |
| D-12 | Access token | JWT HS256 assinado com `JWT_SECRET`; leva só o id e o papel. O usuário é lido do banco a cada requisição: inativo recebe 401 na hora, e as UVRs do gestor vêm do banco. |
| D-13 | Tokens opacos | Refresh token e token do dispositivo gerados com `secrets.token_urlsafe(32)` e guardados como SHA-256; a busca é direta pelo hash. |
| D-14 | Usuário atual | `GET /auth/me` devolve id, nome, e-mail, papel e UVRs vinculadas. |
| D-15 | Senha pelo Admin | O Admin pode redefinir a senha de outro usuário na edição; isso revoga os refresh tokens dele. |
| D-16 | Vínculos | PUT com a lista completa de UVRs do gestor; gestor inativo pode receber vínculos; a criação do usuário não recebe UVRs. |
| D-17 | CEP | Aceito com ou sem hífen; gravado com 8 dígitos. |
| D-18 | UVRs do Gestor | O Gestor lista e consulta as UVRs vinculadas a ele, só leitura. |
| D-19 | Cidades | Cidades de uma UF em lista completa, ordenada por nome, sem paginação. |
| D-20 | Reativar dispositivo | O token anterior volta a valer. |
| D-21 | Lote | Token inválido: 401; dispositivo inativo: 403; lote vazio aceito como contato; lote acima do limite: 413; `last_batch_count` conta todos os itens recebidos. |
| D-22 | Item recusado | Identificado pelo índice no lote e pelo `id` (quando legível), com código fixo e mensagem. |
| D-23 | `recorded_at` | Sem fuso, é tratado como UTC; no futuro, é aceito como veio. |
| D-24 | Mover dispositivo | Não pode ir para UVR inativa (RN-06). |
| D-25 | Totais por dia | Separados por UVR; aparecem todas as UVRs do filtro ou do escopo, inclusive inativas; dias sem coleta com zero. |
| D-26 | Lista de coletas | Mostra o nome da UVR e o identificador do dispositivo (também no CSV); mais recentes primeiro. |
| D-27 | CSV | Separador `;`, UTF-8 com BOM, cabeçalhos em português, datas no fuso do RNF-11. |
| D-28 | Mapa de calor | Pontos brutos; filtro de tipo opcional, padrão `success` e `issue`. |
| D-29 | Rotas | Entram os turnos com `started_at` no período; turno sem horário ou sem checkpoint com posição fica de fora. |
| D-30 | Tamanho do período | Sem limite. |
| D-31 | Monitoramento | Endpoint próprio `GET /devices/monitoring`, com o contato mais antigo primeiro. |
| D-32 | Testes | Cada teste de banco roda numa transação desfeita no fim. |
| D-33 | OpenAPI | Endpoints agrupados por tags; rotas protegidas declaram o esquema Bearer (botão "Authorize" do Swagger); erros de cada endpoint documentados. |
| D-34 | Tentativa durante o bloqueio | Não conta como falha; o bloqueio não se estende (RN-17). |
| D-35 | Arquivo do IBGE | CSV `id;nome;uf` gerado uma vez da API pública de localidades do IBGE, com a data de extração no cabeçalho; os ids de `state` e `city` são os códigos do IBGE (RNF-10). |
| D-36 | Valores no CSV | Números com vírgula decimal; datas no formato `AAAA-MM-DD HH:MM:SS`, sem fuso; tipo em inglês (`success`, `issue`), como no banco. |
| D-37 | Token de dispositivo inativo | O Admin pode regenerá-lo; o dispositivo continua inativo. |
| D-38 | Dispositivo sem contato | No monitoramento, os que nunca enviaram lote vêm primeiro. |
| D-39 | Contrato do login | `POST /api/v1/auth/login` devolve `access_token`, `refresh_token` e `token_type`; `GET /api/v1/auth/me` devolve os dados do usuário. Mensagens: 401 "Não autenticado", 403 "Acesso negado", 429 "Muitas tentativas, tente mais tarde". |
| D-40 | Erros 422 | Exceção à D-01 em todos os RFs: a validação do corpo e dos parâmetros usa a resposta padrão do FastAPI (lista de erros, em inglês). |
| D-41 | Índice de `refresh_token` | O índice em `refresh_token.app_user_id` é criado na migração do RF-01. |
| D-42 | `JWT_SECRET` no docker-compose | O compose lê a variável do `.env` e falha com erro claro se ela faltar; o `.env.example` traz só um texto de exemplo (RNF-09). |

## 8. Alterações no modelo ER

Aplicadas em `docs/banco-de-dados/modelo_er.drawio` e `modelo_er.svg`:
- removido `app_user.recycling_unit_id`;
- nova tabela `manager_recycling_unit` (`app_user_id`, `recycling_unit_id`; chave primária composta), para o vínculo N:N gestor–UVR;
- nova tabela `refresh_token` (`id`, `app_user_id`, `token_hash` único, `expires_at`, `revoked_at` anulável, `created_at`);
- `trip.started_at` passou a ser anulável;
- `recycling_unit.name` passou a ser único (RN-19);
- nova tabela `login_attempt` (`id`, `email`, `attempted_at`), para o bloqueio de login (RN-17);
- novas colunas `collection.raw_latitude` e `collection.raw_longitude` (anuláveis), para a posição bruta (RN-22);
- nova tabela `collection_conflict` (`id`, `collection_id`, `device_id`, `payload` JSONB, `received_at`), para as versões divergentes (RN-21).

## 9. Dependências previstas

Dependências do projeto, cada uma ligada a uma decisão acima, aprovadas em 26/12/2026. As versões fixadas estão em `requirements.txt` (aplicação) e `requirements-dev.txt` (testes e lint).

| Uso | Pacote |
|---|---|
| API | fastapi, uvicorn |
| Banco | sqlalchemy[asyncio] (inclui greenlet), asyncpg, geoalchemy2, alembic |
| Configuração | pydantic-settings |
| Validação de e-mail | email-validator (D-09) |
| JWT | pyjwt |
| Hash de senha | argon2-cffi |
| Testes | pytest, pytest-asyncio, pytest-cov, httpx |
| Lint | ruff |
