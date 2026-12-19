# Spec: <nome da feature>

<2 a 4 linhas: quem faz o quê, a regra central e o efeito colateral principal.>

## Por quê

<Três a seis linhas: o problema de hoje, quem sente e o que muda para ele com a feature. Se reaproveita um conceito que já existe no domínio, cite o conceito, não o arquivo.>

## Decisões fechadas

| Decisão | Escolha | Por quê |
| --- | --- | --- |
| <tema da decisão de produto> | <escolha concreta, não a pergunta> | <o que a escolha protege ou o que a alternativa custaria> |

## Regras

**R1. <nome curto>.** <Molde EARS: Sempre / Quando / Enquanto / Se… então / Onde>. Exemplo: <valores reais → resultado>.

**R2. <nome curto>.** Se <condição>, então o sistema deve <resposta e se algo é gravado>. Exemplo: <valores reais → recusa>.

Precedência das recusas: R2 → R1.

## Critérios de aceite

Valores padrão: <setup e dados de teste do projeto usados nos exemplos>.

| ID | Slice | Regra | Quando… | Então… |
| --- | --- | --- | --- | --- |
| CA-01 | S1 | R1 | <ação ou estado, com valores concretos> | <resultado observável: status, corpo, banco, tela> |
| CA-02 | S1 | R2 | <entrada ou estado que dispara a recusa> | <erro do contrato; banco inalterado> |
| CA-03 | S2 | — | <entrada inválida> | <400 do contrato> |

## Fora do escopo

- <o que fica de fora>
- Limitação aceita: <segurança, fuso, concorrência>. Mitigação desta feature: <…>. Correção futura: <…>.

## Decisões técnicas

| Decisão | Por quê | Alternativa descartada | Volta atrás? |
| --- | --- | --- | --- |
| <efeito, não forma no código> | <por quê> | <alternativa> | sim |
| <efeito irreversível> | <por quê> | <alternativa> | não: <o que trava> |

## Modelo de dados

Não se aplica: <motivo, se a feature não cria nem altera dado persistido>.

Se aplicar: tabela Coluna | Tipo | Slice | Observação com o nome real da tabela e da coluna; invariantes entre colunas; ### Migrações em texto, uma por slice, dizendo o que acontece com as linhas que já existem; ### Dados de teste só quando um critério depende disso. Sem SQL e sem comando de gerador.

## Contrato da API

Não se aplica: <motivo, se a feature não cria nem altera endpoint>.

Se aplicar: um bloco ### MÉTODO /caminho (Sx: novo|muda) por endpoint; corpo com tipos e limites em palavras; sucesso em jsonc comentando o slice de cada campo novo; tipos união em TypeScript só para o contrato; tabela Status | code | Quando | Corpo além de code e message | message, cada linha apontando a regra.

## Slices verticais

Cada slice atravessa banco → API → tela, termina com a verificação do projeto passando e o fluxo conferido no navegador, e vira um commit.

### S1. <título>

Entrega: <o que o usuário passa a ver ou fazer>.
Critérios: CA-01 e CA-02 provam R1 e R2.
Muda: <banco, API e tela pelo nome do conceito e do campo; sem arquivo, função, componente ou teste>.
No navegador: <o que o fluxo e2e confere, em comportamento>.

### S2. <título>

Entrega: <…>.
Critérios: CA-03 prova o contrato.
Muda: <…>.
No navegador: <…>.

## Diagrama end-to-end

```mermaid
sequenceDiagram
    participant Ator
    participant Tela
    participant API
    participant Banco
    Note over Ator,Banco: jornada (S1)
    Ator->>Tela: ação
    Tela->>API: pedido
    API->>Banco: grava o conceito
    alt recusa da regra
        API-->>Tela: erro do contrato
    else sucesso
        API-->>Tela: resposta
    end
```
