# Programação Distribuída · PUCPR

Trabalhos da disciplina **Programação Distribuída** do curso de Ciência da Computação da PUCPR, 2026.2.
São três projetos práticos de sistemas distribuídos: um **serviço de log em CORBA** (C++), uma
**eleição de líder** com etcd e o **algoritmo Eco (Wave)** rodando sobre RabbitMQ (os dois em Python).

| Projeto | O que é | Tecnologias |
| --- | --- | --- |
| [`t1-corba-logger`](t1-corba-logger) | Minha parte (interface e servant) de um serviço de log remoto: clientes enviam registros (severidade, endereço, pid, hora, mensagem) e podem perguntar qual foi o último endereço que registrou uma severidade. | CORBA, TAO (ACE ORB), C++, IDL |
| [`tde1-leader-election-etcd`](tde1-leader-election-etcd) | Eleição de líder distribuída: um líder por vez e troca automática quando o líder sai ou cai. | Python, etcd (lock, lease, watch) |
| [`t2-echo-wave-rabbitmq`](t2-echo-wave-rabbitmq) | O algoritmo **Eco**: um iniciador espalha uma requisição pela rede e recebe a resposta de todos os nós. Inclui a especificação formal. | Python, RabbitMQ (AMQP, `pika`) |

## O que estes projetos mostram

- **Objetos distribuídos (RPC):** interface de serviço em CORBA IDL (chamadas oneway, enum, exceção de usuário) e o servant em C++.
- **Coordenação distribuída:** exclusão mútua com lock, lease que expira quando o processo morre e watch que acorda quem está esperando (sem espera ocupada).
- **Algoritmos por troca de mensagens:** máquina de estados em cada nó, inundação com caminho de volta (Wave) e contagem de respostas para saber quando terminou.
- **Middleware orientado a mensagens:** os nós só se comunicam por filas do RabbitMQ (exchange padrão, routing key = id do nó).
- **Especificação formal:** o algoritmo Eco descrito com estados, restrições e eventos/ações, implementado de acordo com ela, e a análise do número de mensagens (2m).

## Estrutura do repositório

```
distributed-systems-pucpr/
├── t1-corba-logger/
│   ├── idl/
│   │   ├── Logger.idl
│   │   └── LoggerI.cpp
│   └── README.md
├── tde1-leader-election-etcd/
│   ├── candidato.py
│   └── README.md
└── t2-echo-wave-rabbitmq/
    ├── componente.py
    ├── starter.py
    ├── docs/
    │   ├── especificacao_formal_eco.pdf
    │   └── resumo_wave_eco.pdf
    └── README.md
```

## Observações

- Os comentários do código estão em português, como na disciplina. O programa de eleição de líder imprime as mensagens em alemão.
- O `starter.py` (T2) foi fornecido pelo professor e está sem alterações, com o cabeçalho original, para o exemplo poder ser executado.
- Os comentários do `LoggerI.cpp` vêm do compilador IDL do TAO; a lógica de `log` e `locate` é minha.
- Os enunciados estão resumidos com as minhas palavras, não copiados.

## Autora

**Deborah Santos Lizardo** · estudante de Ciência da Computação, PUCPR (Curitiba).
O T1 e o T2 foram feitos em dupla com **Ana Júlia Caetano Bento**.
