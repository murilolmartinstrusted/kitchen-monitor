---
name: safe-spec
description: >-
  Escreve specs seguras para tarefas do dia a dia no Kitchen Monitor.
  Cria specs/<feature>/ com spec.md, desafia o plano contra o código,
  registra progress.md e, depois da implementação, valida requisitos
  em validation.md. Use quando o usuário pedir spec, especificação,
  plano, safe-spec, ou para planejar uma tarefa antes de implementar.
---

# safe-spec

Skill para especificar tarefas do dia a dia com regras de negócio, fatias verticais testáveis e validação independente.

Idioma dos artefatos: português. Nomes de arquivo **exatos**: `spec.md`, `progress.md`, `validation.md`. O arquivo temporário do desafio chama-se `challenge.md` e **é apagado** depois da etapa de correção.

## Quando usar

- O usuário pede spec, plano ou especificação de uma tarefa.
- Antes de implementar uma feature, correção ou mudança de comportamento.
- Ao retomar trabalho depois de compactação de sessão.

Não implemente a feature enquanto o spec não estiver fechado (desafio + correção + `progress.md`).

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

## Comandos deste repositório

Inspecione `package.json` de novo a cada spec. No estado atual do Kitchen Monitor:

| Objetivo | Comando |
| --- | --- |
| Lint | `pnpm lint` |
| Build | `pnpm build` |
| Dev | `pnpm dev` |

Não há runner de testes (`pnpm test` ausente). Cada spec deve declarar os comandos reais da feature. Se a fatia exigir teste automatizado e o runner ainda não existir, a fatia inclui criar o runner e o teste. Não invente um comando que o repositório não tem.

## Passo a passo

Siga as etapas **nesta ordem**. Atualize `progress.md` ao terminar cada etapa **depois** que o spec estiver completo. Durante a escrita do spec, anote decisões no próprio `spec.md`.

### 1. Preparar pastas e contexto

1. Crie `specs/` se não existir.
2. Crie `specs/<feature-slug>/`.
3. Leia o pedido do usuário, `README.md`, `package.json` e o código relacionado.
4. Copie os templates desta skill:
   - [templates/spec.md](templates/spec.md) → `specs/<feature-slug>/spec.md`
   - [templates/challenge.md](templates/challenge.md) → use na etapa 4
   - [templates/progress.md](templates/progress.md) → use na etapa 6
   - [templates/validation.md](templates/validation.md) → use na etapa 8

### 2. Escrever `spec.md`

O spec é um plano de alto nível focado em **regras de negócio**. Preencha todas as seções do template:

- **O que será feito**
- **Por que**
- **Contexto** (código, fluxos e restrições reais do repositório)
- **Requisitos de conclusão** (lista numerada `R1`, `R2`, …)
- **Fatias verticais** (cada uma ponta a ponta e testável quando a fatia terminar)
- **Decisões** (toda decisão tomada ao escrever o plano: escolha, motivo, alternativas descartadas)
- **Comandos de teste**

Regras das fatias:

- Cada fatia entrega valor observável de ponta a ponta (UI, API, regra, persistência — o que a tarefa exigir).
- Cada fatia declara **Teste ponta a ponta** e **Critério de pronto**.
- Não fatie por camada técnica isolada (`só o schema`, `só o botão`) sem um teste que atravesse o fluxo.
- Não deixe placeholder (`TODO`, `TBD`, `FIXME`, `{{…}}`, `[preencher]`).

### 3. Validar o spec com o script

Na raiz do repositório:

```bash
python3 .cursor/skills/safe-spec/scripts/validate_spec.py specs/<feature-slug>/spec.md
```

- Saída `0`: spec estruturalmente válido.
- Qualquer outro código: corrija `spec.md` e rode de novo.
- Não avance para o desafio com o script falhando.

O script valida estrutura e regras mínimas do spec. Ele não substitui o desafio contra o código.

### 4. Desafio (`challenge.md`)

Objetivo: achar bugs possíveis e decisões fracas, **checar as afirmações contra o código**, e trazer os achados ao usuário.

1. Escreva `specs/<feature-slug>/challenge.md` a partir do template.
2. Para cada afirmação do spec (arquivos, fluxos, regras, comandos), abra o código e registre se confere, com `arquivo:linha`.
3. Liste bugs possíveis, decisões fracas, requisitos não testáveis e fatias que não fecham ponta a ponta.
4. **Mostre os achados ao usuário.** Pergunte, item a item, se o spec deve ser corrigido.
5. Não altere o spec por conta própria nesta etapa. Espere a decisão do usuário.

O desafio não é fonte de verdade. É insumo para o usuário decidir.

### 5. Correção e exclusão do desafio

1. Aplique em `spec.md` somente as correções que o usuário aprovou.
2. Rode o script de validação de novo.
3. **Apague** `specs/<feature-slug>/challenge.md`.
4. Confirme que o arquivo não existe mais.

A partir daqui, `spec.md` é a única fonte de verdade. Não recrie `challenge.md` salvo se o usuário pedir um novo ciclo de spec.

### 6. Escrever `progress.md`

Só depois do spec completo (validado, desafiado, corrigido, `challenge.md` apagado).

`progress.md` registra:

- etapas do spec
- o que foi concluído
- decisões tomadas em cada etapa
- estado atual e próximo passo

Uma sessão compactada precisa conseguir recuperar o trabalho só com `progress.md` + git.

### 7. Implementar

Implemente fatia a fatia, na ordem do spec.

- Ao terminar cada fatia, rode o teste ponta a ponta daquela fatia.
- Atualize `progress.md` (feito, decisões novas, comandos rodados, hashes de commit).
- Não mude regra de negócio sem atualizar `spec.md` e registrar a decisão.

### 8. Validação final (`validation.md`) — duas passagens, subagente independente

Rode **somente depois que toda a implementação estiver feita**.

A validação **não** é feita pelo agente que implementou. Dispare um **subagente independente**.

#### Passagem 1

O subagente:

1. Lê `spec.md` (fonte de verdade) e o código.
2. Confere **cada requisito** ponto a ponto: atendido ou não, com prova `arquivo:linha`.
3. Confere se tudo o que foi feito tem testes bem escritos e cobertura completa em relação ao spec.
4. Roda os **comandos de teste de cada fatia**.
5. Escreve `specs/<feature-slug>/validation.md` com tudo o que encontrou: testes faltando, testes fracos, o que passou e o que falhou contra o spec, sempre com `arquivo:linha`.

O agente principal **não** edita esse primeiro `validation.md` para suavizar achados.

#### Correção

O agente principal corrige implementação e testes conforme os achados da passagem 1. Atualiza `progress.md`.

#### Passagem 2

Outra execução em subagente independente (pode ser um novo subagente):

1. Relê `spec.md` e o código já corrigido.
2. Recheca **tudo** de novo: requisitos, provas `arquivo:linha`, qualidade dos testes, cobertura, comandos de cada fatia.
3. Reescreve `validation.md` com o resultado da segunda passagem.

A feature só está concluída quando a passagem 2 não deixar requisito sem prova nem teste faltando/fraco.

## Templates e script

| Arquivo | Uso |
| --- | --- |
| [templates/spec.md](templates/spec.md) | Modelo de `spec.md` |
| [templates/challenge.md](templates/challenge.md) | Modelo temporário do desafio |
| [templates/progress.md](templates/progress.md) | Modelo de `progress.md` |
| [templates/validation.md](templates/validation.md) | Modelo de `validation.md` |
| [scripts/validate_spec.py](scripts/validate_spec.py) | Valida a estrutura de `spec.md` |

Fixtures mínimas para o script (não são specs de produto):

- [fixtures/valid-feature/spec.md](fixtures/valid-feature/spec.md) — deve passar
- [fixtures/invalid-feature/spec.md](fixtures/invalid-feature/spec.md) — deve falhar

```bash
python3 .cursor/skills/safe-spec/scripts/validate_spec.py --self-test
```
