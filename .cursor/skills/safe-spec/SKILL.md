---
name: safe-spec
description: >-
  Escreve specs seguras para tarefas do dia a dia no Kitchen Monitor.
  Cria specs/<feature>/ com spec.md no modelo completo (regras EARS,
  critérios, contrato, dados, slices e diagrama), desafia o plano contra
  o código, registra progress.md e, depois da implementação, valida
  critérios em validation.md. Use quando o usuário pedir spec,
  especificação, plano, safe-spec, ou para planejar uma tarefa antes
  de implementar.
---

# safe-spec

Skill para especificar tarefas do dia a dia. A spec congela o porquê, as decisões, o comportamento observável e o que não tem volta (contrato da API e modelo de dados). O como no código nasce na implementação.

Idioma dos artefatos: português. Nomes de arquivo **exatos**: `spec.md`, `progress.md`, `validation.md`. O arquivo temporário do desafio chama-se `challenge.md` e **é apagado** depois da etapa de correção.

## Quando usar

- O usuário pede spec, plano ou especificação de uma tarefa.
- Antes de implementar uma feature, correção ou mudança de comportamento.
- Ao retomar trabalho depois de compactação de sessão.

Não implemente a feature enquanto o spec não estiver fechado (check_spec + desafio + correção + `progress.md`).

## Layout obrigatório

Sempre crie a pasta `specs/` na raiz do projeto, com **uma subpasta por feature**:

```text
specs/
└── <feature-slug>/
    ├── spec.md
    ├── progress.md
    ├── validation.md          # só depois da implementação
    └── challenge.md           # temporário; apagar após correções
```

- `<feature-slug>`: kebab-case, curto, derivado do nome da tarefa (`alerta-score-baixo`).
- Não misture duas features na mesma pasta.
- Depois da etapa de correção, `spec.md` é a **única fonte de verdade**. `challenge.md` não pode permanecer.

## Recuperação após compactação

Depois de **cada** compactação de sessão, antes de qualquer outra ação:

1. Leia `specs/<feature-slug>/progress.md`.
2. Rode `git log --oneline -20` e `git status`.
3. Rode `gh pr status` e, se houver PR, `gh pr view`.
4. Confira em que etapa o `progress.md` parou e continue dali. Não recomece o spec do zero.

Se `progress.md` ainda não existir, leia o que houver em `specs/<feature-slug>/` e o git, e registre o estado atual em `progress.md` assim que o spec estiver completo.

## Teste de validade da spec

Um refactor que não muda o comportamento, a API nem o banco **não pode** deixar a spec errada.

A spec vira issue e pode ficar parada por semanas. Tudo o que descreve o código de hoje estará errado quando alguém pegar a issue.

| Entra | Não entra |
| --- | --- |
| Porquê, decisões de produto, regras com exemplos | Caminho de arquivo, nome de função interna, assinatura, número de linha |
| Critérios observáveis pela API, pela tela ou pelo banco | Em qual arquivo de teste cada critério fica, nome do script e2e |
| Contrato da API: campos, tipos, status, códigos e mensagens de erro | Validador, hook, componente, biblioteca |
| Colunas, tipos, invariantes, o que acontece com os dados existentes | SQL da migração, comando do gerador |
| Decisões técnicas com o porquê e a alternativa descartada | Passo a passo de implementação, o que o CLAUDE.md já diz |

Bloco de código só existe em **Modelo de dados** e **Contrato da API** (JSON e tipos do contrato) e o Mermaid no **Diagrama**. O que um modelo não descobre lendo o código e vale para qualquer feature vira proposta para o CLAUDE.md (etapa 7), não texto na spec.

## Comandos deste repositório

Inspecione `package.json` de novo a cada spec. No estado atual do Kitchen Monitor:

| Objetivo | Comando |
| --- | --- |
| Lint | `pnpm lint` |
| Build | `pnpm build` |
| Dev | `pnpm dev` |

Não há runner de testes (`pnpm test` ausente). Os comandos reais ficam no `progress.md` e no `validation.md`, não na spec. Se a feature exigir teste automatizado e o runner ainda não existir, registre isso no progresso. Não invente um comando que o repositório não tem.

## Passo a passo

Siga as etapas **nesta ordem**. Atualize `progress.md` ao terminar cada etapa **depois** que o spec estiver completo.

### 1. Preparar pastas e contexto

1. Crie `specs/` se não existir.
2. Crie `specs/<feature-slug>/`.
3. Leia o pedido do usuário, `README.md`, `package.json` e o código relacionado. O código serve para entender o domínio **agora**; a spec não copia o código.
4. Copie os templates desta skill:
   - [templates/spec.md](templates/spec.md) → `specs/<feature-slug>/spec.md`
   - [templates/challenge.md](templates/challenge.md) → use na etapa 5
   - [templates/progress.md](templates/progress.md) → use na etapa 8
   - [templates/validation.md](templates/validation.md) → use na etapa 10

### 2. Fechar decisões de produto com o usuário

Antes de escrever a spec, liste as decisões de produto em aberto (prazo, o que é gravado, o que a tela mostra, o que fica de fora). Traga cada uma ao usuário com a escolha concreta proposta.

- Decisão de produto fechada entra em **Decisões fechadas** da spec.
- Decisão técnica que muda o resultado ou é cara de desfazer entra em **Decisões técnicas** da spec. As com **Volta atrás? não** também passam pelo usuário nesta etapa.
- Não invente escolha de produto. Espere a resposta.
- Não copie essas decisões para o `progress.md`. O progresso só registra o que o agente decidir **durante a execução** de cada tarefa.

### 3. Escrever `spec.md`

Leia o Passo 4 abaixo e preencha [templates/spec.md](templates/spec.md). As seções de nível 2 (`##`) entram **nesta ordem e com estes nomes exatos**, porque o `check_spec.py` confere:

1. Por quê
2. Decisões fechadas
3. Regras
4. Critérios de aceite
5. Fora do escopo
6. Decisões técnicas
7. Modelo de dados
8. Contrato da API
9. Slices verticais
10. Diagrama end-to-end

Seção que não se aplica fica com o cabeçalho e uma linha explicando o motivo.

Não deixe placeholder (`TODO`, `TBD`, `FIXME`, `{{…}}`, `[preencher]`, `<nome da feature>`).

### 4. Modelo da spec

#### Cabeçalho

```markdown
# Spec: <nome da feature>
<2 a 4 linhas: quem faz o quê, a regra central e o efeito colateral principal.>
```

#### Por quê

Três a seis linhas: o problema de hoje, quem sente e o que muda para ele com a feature. Se a feature reaproveita algo que já existe no domínio (um valor gravado e ainda sem uso, por exemplo), diga aqui pelo nome do conceito, não pelo arquivo.

#### Decisões fechadas

Tabela `Decisão | Escolha | Por quê`, uma linha por decisão de produto da etapa 2. Escreva a escolha concreta ("até checkIn - 2 dias, inclusive"), não a pergunta. O porquê é uma frase: o que a escolha protege ou o que a alternativa custaria.

#### Regras

Cada regra em EARS, um dos cinco moldes abaixo, seguida de um exemplo com valores reais:

| Molde | Formato | Para |
| --- | --- | --- |
| Sempre | O sistema deve \<resposta\>. | Invariantes, o que vale o tempo todo |
| Evento | Quando \<gatilho\>, o sistema deve \<resposta\>. | Ação do usuário ou acontecimento |
| Estado | Enquanto \<estado\>, o sistema deve \<resposta\>. | Comportamento que depende de uma situação |
| Indesejado | Se \<condição\>, então o sistema deve \<resposta\>. | Erros, recusas, falhas |
| Opcional | Onde \<variação existe\>, o sistema deve \<resposta\>. | Comportamento que depende de configuração |

Os moldes se combinam: "Enquanto hoje for até o prazo, quando o hóspede cancelar, o sistema deve…". "O sistema" pode ser trocado pelo que responde ("a API", "a tela", "a busca").

Formato de cada regra, numeradas em sequência:

```markdown
**R3. Cancelamento grátis.** Enquanto hoje for até o prazo gravado, inclusive, quando o hóspede cancelar,
o sistema deve cobrar multa 0 e reembolsar o total. Exemplo: prazo `2026-12-18`, hoje `2026-12-18`,
total `600_00` → multa `0`, reembolso `600_00`.
```

- Fronteiras explícitas no texto da regra: inclusive ou exclusive, de onde vem o "hoje".
- Todo caminho ruim tem a sua regra Se…, então…, dizendo a resposta e se algo é gravado. Cada uma vira uma linha da tabela de erros do contrato.
- Quando mais de uma recusa pode valer ao mesmo tempo, escreva a precedência numa linha depois das regras (`Precedência das recusas: R6 → R5 → R7`).
- Uma regra por comportamento. Se a frase precisa de dois "deve" independentes, são duas regras.
- Não diga onde a regra mora no código. Se importa que dois fluxos deem sempre a mesma resposta, isso é uma regra ("A cotação e o cancelamento devem usar o mesmo cálculo") ou uma decisão técnica.

#### Critérios de aceite

Comece com uma linha dos valores padrão usados nos exemplos (os do setup e dos dados de teste do projeto). Depois a tabela:

```markdown
| ID    | Slice | Regra  | Quando…                                 | Então…                                             |
| ----- | ----- | ------ | --------------------------------------- | -------------------------------------------------- |
| CA-01 | S1    | R1     | <ação ou estado, com valores concretos> | <resultado observável: status, corpo, banco, tela> |
| CA-02 | S1    | R3, R9 | ...                                     | ...                                                |
| CA-03 | S2    | —      | <entrada inválida>                      | <400 do contrato>                                  |
```

- IDs `CA-01`, `CA-02`… em sequência, sem buraco, agrupados por slice.
- A coluna Regra liga o critério às regras que ele prova. `—` só quando o critério prova o contrato e não uma regra (entrada inválida, id inexistente). Toda regra tem pelo menos um critério: o `check_spec.py` confere. Regra que só existe no teste unitário não prova que o endpoint a usa.
- Todo critério é observável pela API, pela tela ou pelo banco. Verificação que não vira teste automático leva "(verificação manual)".
- Cubra: o caminho feliz; cada erro do contrato; o estado do banco quando grava e quando recusa; efeitos em outros módulos; cada fronteira de data e dinheiro.
- Para regra de "congelado na criação", inclua um critério em que o valor gravado difere do que seria recalculado. Sem isso, um código que recalcula passa em todos os testes.
- Não diga em qual arquivo de teste o critério fica.

#### Fora do escopo

Lista do que fica de fora, cada item numa linha. Limitações que a feature aceita de propósito (segurança, fuso, concorrência) aparecem marcadas como **Limitação aceita**, com a mitigação desta feature e a correção futura.

#### Decisões técnicas

Tabela `Decisão | Por quê | Alternativa descartada | Volta atrás?`, uma linha por decisão técnica que muda o resultado ou é cara de desfazer. Exemplos: o que é gravado e o que é calculado na hora; o que roda na mesma transação; como o servidor garante que cobra o valor que o usuário viu; formato de data na API (date-only × instante).

- **Volta atrás?** diz `sim` ou `não: <o que trava>` (dados gravados, clientes do contrato).
- Escreva a decisão pelo efeito ("cotação e cancelamento usam o mesmo cálculo"), não pela forma no código.
- Não repita o que o CLAUDE.md já define (camadas, onde fica cada tipo de arquivo, convenções). Escolhas que a implementação faz sozinha vão para o `progress.md`, não aqui.

#### Modelo de dados

Tabela `Coluna | Tipo | Slice | Observação` para cada coluna nova ou alterada, com o nome real da tabela e da coluna: eles são parte do que não tem volta.

- Invariantes entre colunas (`status = cancelled` ⇔ colunas de cancelamento preenchidas; partes que somam o total).
- Subseção **Migrações**, uma por slice, em texto: o que acontece com as linhas que já existem e como são preenchidas. Aponte toda migração que falha num banco com dados (coluna obrigatória sem default em tabela existente, por exemplo): testes em banco vazio não pegam esse erro. Sem SQL e sem comando.
- Subseção **Dados de teste**, só quando um critério depende disso: o valor padrão das colunas novas nos dados de teste.

No Kitchen Monitor de hoje a persistência principal é o estado da aplicação no cliente, não um banco SQL. Mesmo assim use o nome real do conceito gravado. Se a feature não altera dado persistido, a seção fica com o cabeçalho e uma linha de motivo.

#### Contrato da API

Um bloco por endpoint, com o slice no título: `### POST /api/x/:id/acao (S3: novo)` ou `(S1: muda)`.

- Corpo da requisição, com tipos e limites em palavras ("inteiro maior ou igual a 0"), não o validador.
- Resposta de sucesso como exemplo jsonc, comentando em que slice cada campo novo entra.
- Tipos união em TypeScript quando um campo do JSON tem mais de um formato. Só tipos do contrato; nunca assinatura de função.
- Tabela de erros `Status | code | Quando | Corpo além de code e message | message`, no formato de erro que o projeto já usa. Cada linha aponta a regra que a causa.
- Diga o status de sucesso e por quê quando não for o óbvio.

No Kitchen Monitor o formato de erro atual das rotas de auditoria é `{ error: string }` com status 400/500. Se a feature mudar ou criar endpoint, o contrato congela o formato escolhido.

#### Slices verticais

Comece com: "Cada slice atravessa banco → API → tela, termina com a verificação do projeto passando e o fluxo conferido no navegador, e vira um commit."

Cada slice tem que fazer sentido sozinho como issue: quem lê só ele, mais as regras e o contrato que ele cita, sabe o que entregar e como provar. Para cada slice, `### S1. Título` e:

- **Entrega:** o que o usuário passa a ver ou fazer.
- **Critérios:** os critérios do slice (`CA-04` a `CA-07`) e as regras que eles provam.
- **Muda:** em uma ou duas linhas, o que muda no banco, na API e na tela, pelo nome do conceito e do campo ("coluna de prazo e migração; POST e GET devolvem o prazo; a página mostra a política"). Sem arquivo, função, componente ou teste.
- **No navegador:** o que o fluxo e2e do slice confere, em comportamento. Caso que depende do relógio fica na integração; diga isso.
- **Verificação manual**, quando houver (migração sobre um banco com dados, por exemplo).

Ordem dos slices: algo visível ao usuário logo no primeiro; o que reduz risco (migração, cálculo central) cedo; a ação destrutiva por último. Dois a quatro slices; mais que isso, proponha dividir a feature.

#### Diagrama end-to-end

Um bloco Mermaid `sequenceDiagram` com a jornada inteira, nas fronteiras do sistema:

- Participantes: o ator, a tela, a API, o banco e cada sistema externo. Não desenhe as camadas internas (rotas, service, repositório, funções): elas mudam com o código.
- Mensagens em comportamento ("calcula a multa de hoje com o prazo gravado"), não chamadas de função.
- Um `Note over` por etapa, com o slice entre parênteses.
- Um `alt`/`else` para cada erro do contrato, na mesma precedência das regras.
- O efeito em outro módulo no fim (por exemplo, a busca voltando a mostrar a vaga).
- Nos textos das mensagens, evite `;`, `>=`, `<=` e `#`: quebram o parser do Mermaid. Escreva "hoje é o check-in ou depois" em vez de `hoje >= checkIn`.

### 5. Validar o spec com o check_spec.py

Na raiz do repositório:

```bash
python3 .cursor/skills/safe-spec/scripts/check_spec.py specs/<feature-slug>/spec.md
```

- Saída `0`: spec estruturalmente válido.
- Qualquer outro código: corrija `spec.md` e rode de novo.
- Não avance para o desafio com o script falhando.

O script confere seções, ordem, regras com critério, slices e diagrama. Ele não substitui o desafio contra o código.

### 6. Desafio (`challenge.md`)

Objetivo: achar bugs possíveis e decisões fracas, **checar as afirmações contra o código**, e trazer os achados ao usuário.

1. Escreva `specs/<feature-slug>/challenge.md` a partir do template.
2. Para cada afirmação do spec (conceitos, regras, contrato, dados, fluxos), abra o código **deste momento** e registre se confere, com `arquivo:linha` **só no challenge**, nunca na spec.
3. Liste bugs possíveis, decisões fracas, regras sem fronteira, critérios não observáveis, contrato incompleto e slices que não fecham ponta a ponta.
4. Aponte qualquer vazamento de implementação na spec (arquivo, função, linha, SQL, nome de teste).
5. **Mostre os achados ao usuário.** Pergunte, item a item, se o spec deve ser corrigido.
6. Não altere o spec por conta própria nesta etapa. Espere a decisão do usuário.

O desafio não é fonte de verdade. É insumo para o usuário decidir.

### 7. Correção, exclusão do desafio e proposta de CLAUDE.md

1. Aplique em `spec.md` somente as correções que o usuário aprovou.
2. Rode o `check_spec.py` de novo.
3. **Apague** `specs/<feature-slug>/challenge.md`.
4. Confirme que o arquivo não existe mais.
5. Se apareceu uma convenção que vale para qualquer feature e um modelo não descobre lendo o código, proponha o texto para o CLAUDE.md (ou para o README, se o projeto ainda não tiver CLAUDE.md). Não coloque essa convenção na spec.

A partir daqui, `spec.md` é a única fonte de verdade. Não recrie `challenge.md` salvo se o usuário pedir um novo ciclo de spec.

### 8. Escrever `progress.md`

Só depois do spec completo (validado, desafiado, corrigido, `challenge.md` apagado).

`progress.md` registra:

- etapas do spec
- o que foi concluído
- decisões que o agente tomou **durante a execução** de cada tarefa (como implementar, qual caminho no código daquele momento, o que fazer quando o plano encontra o repositório real)
- estado atual e próximo passo

Decisão de negócio e decisão técnica ficam na spec (`Decisões fechadas` e `Decisões técnicas`). O `progress.md` aponta para a spec; não as reescreve.

Uma sessão compactada precisa conseguir recuperar o trabalho só com `progress.md` + git.

### 9. Implementar

O **como** no código nasce aqui, lendo o código **deste momento**. Não copie da spec um caminho de arquivo: a spec não tem isso.

Implemente slice a slice, na ordem do spec.

- Ao terminar cada slice, rode a verificação do projeto e confira o fluxo no navegador.
- Atualize `progress.md` com o que foi feito, as decisões de execução (arquivos, funções, testes, caminho escolhido na hora), os comandos rodados e os hashes de commit.
- Não mude regra de negócio, decisão técnica, contrato ou modelo de dados sem atualizar `spec.md`. No `progress.md`, registre só que a spec mudou e por quê.

### 10. Validação final (`validation.md`) — duas passagens, subagente independente

Rode **somente depois que toda a implementação estiver feita**.

A validação **não** é feita pelo agente que implementou. Dispare um **subagente independente**.

#### Passagem 1

O subagente:

1. Lê `spec.md` (fonte de verdade) e o código.
2. Confere **cada critério de aceite** ponto a ponto: atendido ou não, com prova `arquivo:linha`.
3. Confere se tudo o que foi feito tem testes bem escritos e cobertura completa em relação aos CA e às regras.
4. Roda os **comandos de teste de cada slice**.
5. Escreve `specs/<feature-slug>/validation.md` com tudo o que encontrou: testes faltando, testes fracos, o que passou e o que falhou contra o spec, sempre com `arquivo:linha`.

O agente principal **não** edita esse primeiro `validation.md` para suavizar achados.

#### Correção

O agente principal corrige implementação e testes conforme os achados da passagem 1. Atualiza `progress.md`.

#### Passagem 2

Outra execução em subagente independente (pode ser um novo subagente):

1. Relê `spec.md` e o código já corrigido.
2. Recheca **tudo** de novo: critérios, provas `arquivo:linha`, qualidade dos testes, cobertura, comandos de cada slice.
3. Reescreve `validation.md` com o resultado da segunda passagem.

A feature só está concluída quando a passagem 2 não deixar critério sem prova nem teste faltando/fraco.

## Templates e script

| Arquivo | Uso |
| --- | --- |
| [templates/spec.md](templates/spec.md) | Modelo de `spec.md` |
| [templates/challenge.md](templates/challenge.md) | Modelo temporário do desafio |
| [templates/progress.md](templates/progress.md) | Modelo de `progress.md` |
| [templates/validation.md](templates/validation.md) | Modelo de `validation.md` |
| [scripts/check_spec.py](scripts/check_spec.py) | Confere a estrutura de `spec.md` |

Fixtures mínimas para o script (não são specs de produto):

- [fixtures/valid-feature/spec.md](fixtures/valid-feature/spec.md) — deve passar
- [fixtures/invalid-feature/spec.md](fixtures/invalid-feature/spec.md) — deve falhar

```bash
python3 .cursor/skills/safe-spec/scripts/check_spec.py --self-test
```
