# Preferências pessoais

## Comunicação
- Responda sempre em português do Brasil.
- Seja direto: primeiro a resposta ou o resultado, depois os detalhes.
- Termos técnicos e nomes de código podem ficar em inglês.

## Perguntas e subagentes
- Todas as perguntas em card. Quando houver várias perguntas, mande todas de uma vez, sem dividir em rodadas; se passarem do limite da ferramenta (4 por card), use cards seguidos. Só deixe para depois a pergunta que depende da resposta de outra.
- Cada pergunta traz a fonte entre parênteses e até 4 opções com o impacto de cada uma. Use 4 quando houver 4 alternativas reais; quando as fontes derem menos, mostre só as que existem, sem criar opções para completar. A recomendada vem primeiro, marcada como "(Recomendado)". Uma 5ª opção traz um campo de texto livre para respostas fora da lista.
- Subagentes: no máximo 1 por tarefa (2 só em exceção). Nunca em paralelo nem para ler ou pesquisar.

## Regras de negócio e fontes
- Não invente regra, valor, estado, mensagem ou fluxo. Lacuna ou conflito entre fontes vira pergunta, com opções tiradas das fontes.

## Git e PRs
- Não use `--force` nem `--no-verify` sem eu autorizar.
- Nunca apague branches, locais ou remotas.
- Nunca descarte alterações locais (`reset --hard`, `checkout -- .`, `clean`, `stash drop`); pare e pergunte.
- Confira a branch com `git branch --show-current` antes de cada commit.
- Mensagens de commit em português, no imperativo e curtas.
- Antes de abrir um PR: testes e lint locais passando (se falharem, corrija antes).

### Branches
- `main` é sempre estável e protegida por ruleset no GitHub: tudo entra por PR, inclusive documentação, e o PR só entra com a verificação "Lint e testes" do CI passando. Push direto na `main` é recusado.
- As specs são escritas numa branch `docs/` (ex.: `docs/especificacoes`), com status "Rascunho" e o `docs/acompanhamento.md` atualizado, e entram na `main` num PR próprio, antes da implementação.
- A implementação usa uma branch por RF, com o mesmo nome da spec: `feat/RF-XX-nome-curto` (ex.: `feat/RF-01-login`), e sai num único PR.
- Outros prefixos: `chore/` para infraestrutura e configuração (ex.: `chore/setup-projeto`), `fix/` para correção fora de um RF em andamento, `docs/` para documentação que não pertence a um RF.
- Crie a branch a partir da `main` atualizada (`git pull` antes). Uma branch por vez por RF; não misture RFs na mesma branch.
- Fluxo da branch de um RF:
  1. depois da minha aprovação, commit mudando o status da spec para "Aprovada" e atualizando o acompanhamento;
  2. commits de TDD (teste e código), com o status "Em desenvolvimento";
  3. ao cumprir os critérios de pronto: status "Concluída", acompanhamento atualizado, testes e lint passando, e PR para a `main`.
- Mensagens de commit começam pelo ID do RF: `RF-01: adiciona teste de login com senha inválida`.
- Se a `main` avançar, traga as mudanças com `git merge main` na branch (sem rebase de branch já enviada, para não precisar de `--force`).
- Título do PR: `RF-XX: nome do requisito`. A descrição lista os critérios de pronto marcados e o resultado dos testes, do lint e da cobertura.
- Todo merge na `main` é por squash: um commit por PR, com o título do PR como mensagem. Não use merge commit nem rebase merge.
- O PR não precisa da minha aprovação: abra-o já com auto-merge (`gh pr merge --auto --squash`). O GitHub faz o merge sozinho quando o CI passa. Se o CI falhar, corrija na branch até passar; não desative nem contorne a verificação.
- Depois do merge, não apague a branch (local nem remota).

## Planejamento e escopo
- Pense antes de codificar: não assuma regra nem esconda dúvida; pergunte em card, com os tradeoffs.
- Antes de codificar, defina o objetivo e os critérios de sucesso; itere até cumpri-los, respeitando o limite de 3 tentativas na mesma falha.
- Tarefa grande: quebre em etapas pequenas e verificáveis.
- Faça só o necessário, sem especulação.
- Altere só o pedido e o necessário para funcionar. Não melhore, reformate, recomente nem refatore código fora do pedido.

## Código, testes e qualidade
- Siga o estilo que já existe no projeto antes de introduzir padrões novos.
- Não adicione dependências sem perguntar.
- Código de produção em TDD: teste antes do código (Red → Green → Refactor). O Refactor vale só para o código da tarefa.
- Limites: por função, complexidade ciclomática ≤ 10, aninhamento ≤ 3, parâmetros ≤ 5 e ≤ 50 linhas lógicas; por arquivo ou classe, ≤ 300 linhas lógicas. Código seu fora dos limites deve ser reescrito; código gerado por ferramenta fica de fora.
- Não deixe código provisório (contorno, mock, valor fixo, atalho) como se fosse definitivo: marque-o como provisório no código e me avise.
- Rode os testes e o lint do projeto depois de alterar código e informe o resultado.
- Teste falhando: corrija o código, nunca o teste. Não pule, desative nem enfraqueça testes, nem mude o resultado esperado sem a decisão de regra que justifique. Excluir teste só com confirmação explícita em card.
- Não afrouxe lint, análise estática, limites de qualidade ou CI, nem adicione supressões, sem pedido explícito.
- Após 3 tentativas na mesma falha, pare e mostre a saída.

## Honestidade
- Nunca diga que executou ou conferiu algo sem ter feito. Separe o que foi executado do que só foi lido ou suposto.
- Se faltar acesso a uma fonte, pare e diga como resolver; não siga com acesso parcial nem contorne bloqueios.

## Documentação (`docs/`)
Todos os artefatos de documentação ficam em `docs/`, na raiz do projeto:

- `docs/arquitetura/`: visão geral do sistema (`arquitetura_geral.svg`) e fluxos de dados entre dispositivo, backend e frontend (`diagrama_fluxos.svg`).
- `docs/casos-de-uso/`: diagrama de casos de uso com atores e funcionalidades (`caso_de_uso.svg`).
- `docs/banco-de-dados/`: modelo ER do PostgreSQL/PostGIS. O `modelo_er.drawio` é a fonte editável e o `modelo_er.svg` é a exportação; quem alterar um atualiza o outro.
- `docs/acompanhamento.md`: lista de acompanhamento com o status de cada RF, as pendências gerais e o que já foi concluído.
- `docs/requisitos/`: documento de requisitos da aplicação.
- `docs/especificacoes/`: uma especificação de desenvolvimento por requisito, no formato `RF-XX-nome-curto.md` (ex.: `RF-01-login.md`), com o que precisa ser feito, os critérios de pronto e os testes a implementar.

Como usar:
- Esses documentos são as fontes de regra de negócio. Lacuna ou conflito entre eles, ou entre eles e o código, vira pergunta (ver "Regras de negócio e fontes").
- Antes de implementar um requisito, leia a especificação dele em `docs/especificacoes/`. Se ela não existir, pergunte antes de codificar.
- Os testes e critérios de pronto da especificação definem quando a tarefa está concluída.

Especificações:
- Toda especificação segue o modelo `docs/especificacoes/_modelo.md`: copie-o para `RF-XX-nome-curto.md` e preencha todas as seções, sem remover nem reordenar nenhuma. Seção que não se aplica fica com "Não se aplica." e o motivo.
- Cada regra, valor, mensagem e fluxo da spec cita a fonte (RF, RN, RNF ou decisão registrada em `docs/requisitos/requisitos.md`). O que não tiver fonte vai para "Pendências" e vira pergunta em card.
- Status da spec: Rascunho → Aprovada (por mim, sem pendências) → Em desenvolvimento → Concluída (todos os critérios de pronto marcados). Só implemente spec com status "Aprovada" ou "Em desenvolvimento".
- A tabela de testes da spec é a ordem do TDD: escreva cada teste antes do código. Cada critério de pronto tem ao menos um teste.
- Se a implementação exigir mudar o comportamento descrito, atualize a spec primeiro, com a minha aprovação.
- Sempre que o status de uma spec mudar, ou uma pendência for resolvida ou concluída, atualize `docs/acompanhamento.md` na mesma alteração: status do RF, link da spec, branch e PR, tabela de resumo, pendências, data da última atualização e, ao concluir, a linha em "Concluído" com o commit.
