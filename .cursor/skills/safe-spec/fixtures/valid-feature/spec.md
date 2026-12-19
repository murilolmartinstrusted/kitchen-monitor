# Spec: Conferir o check_spec com uma fixture

O autor da skill valida um spec.md no modelo completo.
A regra central é aceitar spec válido e recusar spec incompleto.
O efeito colateral é falhar quando uma regra fica sem critério de aceite.

## Por quê

Hoje o spec curto demais não sobrevive semanas parado como issue.
Quem pega a issue depois mistura regra de negócio com detalhe de código.
Com este modelo, o porquê, as regras e o contrato ficam congelados.
O como no código nasce só na implementação, lendo o repositório daquele dia.

## Decisões fechadas

| Decisão | Escolha | Por quê |
| --- | --- | --- |
| Onde vive a fixture | Dentro da skill, fora da pasta de specs de produto | Evita criar spec de feature só para testar o script. |

## Regras

**R1. Spec válido passa.** O sistema deve aceitar um spec.md que segue este modelo. Exemplo: fixture completa → código 0.

**R2. Spec inválido falha.** Se faltar seção obrigatória, então o sistema deve recusar o spec e listar o erro. Exemplo: spec sem Regras → código diferente de 0, nada é gravado.

## Critérios de aceite

Valores padrão: fixture válida completa neste modelo; fixture inválida sem as seções obrigatórias.

| ID | Slice | Regra | Quando… | Então… |
| --- | --- | --- | --- | --- |
| CA-01 | S1 | R1 | o check_spec lê a fixture válida | código 0 e VALID |
| CA-02 | S2 | R2 | o check_spec lê a fixture inválida | código diferente de 0 e lista de erros |

## Fora do escopo

- Implementar feature de produto do Kitchen Monitor.
- Limitação aceita: a fixture não exercita API real. Mitigação: o self-test cobre a estrutura. Correção futura: o primeiro spec de feature real.

## Decisões técnicas

| Decisão | Por quê | Alternativa descartada | Volta atrás? |
| --- | --- | --- | --- |
| O check_spec confere estrutura, não comportamento de produto | A fixture só prova o validador | Rodar o app | sim |

## Modelo de dados

Não se aplica: a fixture não cria nem altera tabela.

## Contrato da API

Não se aplica: a fixture não expõe endpoint.

## Slices verticais

Cada slice atravessa banco → API → tela, termina com a verificação do projeto passando e o fluxo conferido no navegador, e vira um commit.

### S1. Aceitar spec válido

Entrega: o autor da skill vê o check_spec aceitar a fixture válida.
Critérios: CA-01 prova R1.
Muda: nenhum dado persistido; nenhum endpoint; a verificação do skill passa a usar este modelo.
No navegador: não há tela de produto; a conferência é o comando do check_spec.

### S2. Recusar spec inválido

Entrega: o autor da skill vê o check_spec recusar a fixture inválida.
Critérios: CA-02 prova R2.
Muda: nenhum dado persistido; nenhum endpoint; a recusa lista seções faltando.
No navegador: não há tela de produto; a conferência é o comando do check_spec.

## Diagrama end-to-end

```mermaid
sequenceDiagram
    participant Autor
    participant Skill
    participant Check
    Note over Autor,Check: aceita fixture válida (S1)
    Autor->>Skill: pede para validar o spec
    Skill->>Check: lê o spec
    Check-->>Skill: código 0
    Note over Autor,Check: recusa fixture inválida (S2)
    Autor->>Skill: pede para validar spec incompleto
    Skill->>Check: lê o spec
    alt falta seção obrigatória
        Check-->>Skill: código diferente de 0
    else spec completo
        Check-->>Skill: código 0
    end
```
