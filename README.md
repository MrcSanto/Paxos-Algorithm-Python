# Paxos Consensus Algorithm
Uma implementação educacional do algoritmo de consenso Paxos em Python, desenvolvida para fins acadêmicos e de aprendizado.

## 📋 Sobre o Projeto
Este projeto implementa o algoritmo Paxos clássico de forma simplificada e didática, focando na clareza do código para facilitar o entendimento dos conceitos fundamentais de consenso distribuído. Foi desenvolvido como material de apoio para apresentação acadêmica sobre sistemas distribuídos.

## O que é Paxos?
Paxos é um algoritmo de consenso distribuído que permite que um conjunto de nós em uma rede chegue a um acordo sobre um único valor, mesmo na presença de falhas de rede ou nós. É amplamente utilizado em sistemas distribuídos para garantir consistência.

## 🏗️ Arquitetura
A implementação segue o modelo clássico do Paxos com dois papéis principais:

- `Proposer`: Inicia o processo de consenso propondo valores
- `Acceptor`: Participa do consenso prometendo e aceitando propostas

### Classes Principais
- `Proposal`: Representa uma proposta com ID único e valor
- `Acceptor`: Implementa a lógica dos nós acceptors
- `Proposer`: Implementa a lógica dos nós proposers

## Como Executar

### Pré-requisitos

- Python 3.7 ou superior
- Bibliotecas padrão do Python (typing, dataclasses)
- UV (opcional) - [docs.astral](https://docs.astral.sh/uv/)

### Executando o código

- Linux
  ```bash
  python3 main.py
  ```

- Windows
  ```bash
  python main.py
  ```

O programa executará três cenários de teste que demonstram diferentes aspectos do algoritmo:

  1. Caso ideal sem conflitos
  2. Proposta com ID menor (rejeitada)
  3. Nova proposta deve usar valor já aceito

## 🔍 Funcionamento do Algoritmo

- Fase 1: `PREPARE`
  1. Proposer envia mensagem `PREPARE(n)` com número único `n`
  2. Acceptor promete não aceitar propostas com números menores que `n`
  3. Se já aceitou alguma proposta, retorna a proposta de maior número

- Fase 2: `ACCEPT`
  1. Se maioria prometeu, Proposer envia `ACCEPT-REQUEST(n, v)`
  2. `v` é o valor da proposta aceita de maior número, ou valor original
  3. Acceptor aceita se `n` >= último número prometido
  4. Se maioria aceita, consenso é alcançado

## 📊 Exemplo de Saída

```text
CENÁRIO 1: Caso perfeito
1 proposer, 3 acceptors, sem conflitos

Proposer 1: Iniciando proposta ID 5, valor 'gato'

--- FASE 1: PREPARE (ID 5) ---
  Acceptor 1: Recebeu PREPARE com ID 5
  Acceptor 1: PROMETEU ID 5, nenhuma proposta aceita
  Acceptor 2: Recebeu PREPARE com ID 5
  Acceptor 2: PROMETEU ID 5, nenhuma proposta aceita
  Acceptor 3: Recebeu PREPARE com ID 5
  Acceptor 3: PROMETEU ID 5, nenhuma proposta aceita

Proposer 1: Recebeu 3 promessas de 3 acceptors
Proposer 1: Maioria necessária: 2

Proposer 1: Pode usar valor original: 'gato'

--- FASE 2: ACCEPT (ID 5, valor 'gato') ---
  Acceptor 1: Recebeu ACCEPT-REQUEST para ID 5, valor 'gato'
  Acceptor 1: Retornou ACCEPT proposta ID 5, valor 'gato'
  Acceptor 2: Recebeu ACCEPT-REQUEST para ID 5, valor 'gato'
  Acceptor 2: Retornou ACCEPT proposta ID 5, valor 'gato'
  Acceptor 3: Recebeu ACCEPT-REQUEST para ID 5, valor 'gato'
  Acceptor 3: Retornou ACCEPT proposta ID 5, valor 'gato'

Proposer 1: Recebeu 3 aceite(s) de 3 acceptors
Proposer 1: SUCESSO - Valor 'gato' foi escolhido!
```

## 🎯 Características da Implementação

### Funcionalidades Implementadas

- ✅ Algoritmo Paxos básico (2 fases)
- ✅ Verificação de maioria
- ✅ Tratamento de IDs de proposta
- ✅ Preservação de valores já aceitos
- ✅ Estados dos acceptors
- ✅ Logging detalhado das operações

### Limitações (Por Design Educacional)

- Não implementa falhas de rede
- Não tem persistência de dados
- Proposers não são resilientes
- Implementação single-threaded
- Foco na clareza, não na performance

> [!NOTE]
> Esta implementação utiliza Python para maximizar a legibilidade e facilitar o aprendizado.
> 
> Para sistemas distribuídos de produção que requerem alta performance, considere linguagens como Go, Rust ou C++.

## 📚 Recursos Adicionais
Bibliografia utilizada:

- [Paxos Made Simple - Leslie Lamport](https://lamport.azurewebsites.net/pubs/paxos-simple.pdf)
- [The Part-Time Parliament - Leslie Lamport](https://lamport.azurewebsites.net/pubs/lamport-paxos.pdf)