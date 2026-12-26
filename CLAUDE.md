# Preferências pessoais

## Comunicação
- Responda sempre em português do Brasil.
- Seja direto: primeiro a resposta ou o resultado, depois os detalhes.
- Termos técnicos e nomes de código podem ficar em inglês.

## Perguntas e subagentes
- Todas as perguntas em card: até 4 perguntas por card, a fonte entre parênteses e até 4 opções com o impacto de cada uma. Use 4 quando houver 4 alternativas reais; quando as fontes derem menos, mostre só as que existem, sem criar opções para completar. A recomendada vem primeiro, marcada como "(Recomendado)". Uma 5ª opção traz um campo de texto livre para respostas fora da lista.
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
- `docs/requisitos/`: documento de requisitos da aplicação.
- `docs/especificacoes/`: uma especificação de desenvolvimento por requisito, no formato `RF-XX-nome-curto.md` (ex.: `RF-01-login.md`), com o que precisa ser feito, os critérios de pronto e os testes a implementar.

Como usar:
- Esses documentos são as fontes de regra de negócio. Lacuna ou conflito entre eles, ou entre eles e o código, vira pergunta (ver "Regras de negócio e fontes").
- Antes de implementar um requisito, leia a especificação dele em `docs/especificacoes/`. Se ela não existir, pergunte antes de codificar.
- Os testes e critérios de pronto da especificação definem quando a tarefa está concluída.
