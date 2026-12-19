# Spec: Fixture válida do safe-spec

## O que será feito

Esta fixture mínima prova que o script de validação aceita um spec completo. Não descreve uma feature de produto do Kitchen Monitor.

## Por que

O skill precisa de um spec estruturalmente válido para exercitar o validador sem implementar uma feature real.

## Contexto

O repositório Kitchen Monitor usa Next.js e pnpm. Os comandos atuais são `pnpm lint` e `pnpm build`. Esta fixture não altera código da aplicação.

## Requisitos de conclusão

1. R1 — O script `validate_spec.py` termina com código 0 para este arquivo.
2. R2 — Todas as seções obrigatórias permanecem preenchidas, sem placeholder.

## Fatias verticais

### Fatia 1: Validar fixture completa

**Objetivo:** o validador lê este spec e aceita a estrutura.

**Teste ponta a ponta:** rodar `python3 .cursor/skills/safe-spec/scripts/validate_spec.py .cursor/skills/safe-spec/fixtures/valid-feature/spec.md` e obter código de saída 0.

**Critério de pronto:** o comando imprime sucesso e não lista erro.

## Decisões

1. D1 — Decisão: manter a fixture dentro da skill, fora de `specs/`. Motivo: não criar spec de feature de produto só para testar o script. Alternativas descartadas: gravar um spec de exemplo em `specs/`.

## Comandos de teste

- Fixture: `python3 .cursor/skills/safe-spec/scripts/validate_spec.py .cursor/skills/safe-spec/fixtures/valid-feature/spec.md`
- Repositório: `pnpm lint`
