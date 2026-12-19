# Validation: <título da feature>

Passagem: <1 | 2>
Subagente independente: sim
Spec: `specs/<feature-slug>/spec.md`

## Comandos executados

| Slice | Comando | Resultado |
| --- | --- | --- |
| S1 | | passou/falhou |
| S2 | | passou/falhou |
| Repositório | `pnpm lint` | |
| Repositório | `pnpm build` | |

## Critérios de aceite

| ID | Slice | Regra | Atendido? | Prova (arquivo:linha) |
| --- | --- | --- | --- | --- |
| CA-01 | S1 | R1 | sim/não | `caminho:linha` |
| CA-02 | S1 | R2 | sim/não | `caminho:linha` |

## Regras

| ID | Atendida? | Critérios que a provam | Prova (arquivo:linha) |
| --- | --- | --- | --- |
| R1 | | CA-01 | `caminho:linha` |

## Contrato e dados

| Item | Atendido? | Prova (arquivo:linha) |
| --- | --- | --- |
| Endpoint / campo / erro | | |
| Coluna / invariante / migração | | |

## Testes

| Item | Situação | Prova (arquivo:linha) |
| --- | --- | --- |
| Teste faltando | | |
| Teste fraco | | |
| Cobertura vs spec | completa/incompleta | |

## O que passou

1. … — `arquivo:linha`

## O que falhou contra o spec

1. … — `arquivo:linha`

## Achados para correção (passagem 1)

1. …

## Rechecagem (passagem 2)

1. Achado da passagem 1 — corrigido? prova `arquivo:linha`
