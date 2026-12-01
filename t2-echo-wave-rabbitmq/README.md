# Algoritmo Eco (Wave) com RabbitMQ

Implementação do algoritmo **Eco**, um algoritmo de *Wave*: um iniciador envia uma requisição pela
rede inteira e só termina depois que **todos** os nós responderam, juntando o id de cada nó na volta.

Ele estende o flooding (que só vai e nunca avisa quem enviou que todos receberam) com um
**caminho de volta**.

Trabalho em dupla com Ana Júlia Caetano Bento.

## O algoritmo

Dois tipos de mensagem: **R** (requisição, a ida) e **I** (informação, a volta).

1. O **iniciador** envia `R` para todos os vizinhos.
2. Um nó que não é o iniciador e recebe `R` pela primeira vez guarda quem enviou (a sua **entrada**) e repassa `R` para todos os vizinhos **menos a entrada**.
3. Quando o nó já recebeu **`R` ou `I` de todos os vizinhos**, ele junta o próprio id à informação `I` que recebeu e envia `I` para a sua entrada. Um nó cujo único vizinho é a entrada responde na hora.
4. Quando o iniciador recebeu de todos os vizinhos, ele **imprime a lista com o id de todos os nós** e termina.

Um `R` repetido não é repassado de novo, mas conta como "esse vizinho já respondeu".

Restrições: transmissão confiável (TR), grafo conexo (CN), ligações bidirecionais (BL) e um único iniciador (UI).

**Custo:** `R` = 2m − n + 1 mensagens, `I` = n − 1 mensagens, **2m no total** (n nós, m ligações). Cada ligação carrega exatamente duas mensagens.

## Arquivos

- [`componente.py`](componente.py): um nó. Estados `OCIOSO`, `INICIADOR`, `ATIVO`, `OK`; variáveis `entrada`, `cont` (quantos vizinhos já responderam) e `info` (ids coletados); o procedimento `verifica()` fecha o nó quando `cont` é igual ao número de vizinhos.
- [`starter.py`](starter.py): fornecido pelo professor, sem alterações. Envia uma mensagem externa (`STARTER:<msg>`) para o(s) nó(s) indicado(s), que passam a agir como iniciador.
- [`docs/especificacao_formal_eco.pdf`](docs/especificacao_formal_eco.pdf): a especificação formal (estados, restrições, eventos e ações) e a análise do número de mensagens.
- [`docs/resumo_wave_eco.pdf`](docs/resumo_wave_eco.pdf): resumo de estudo com diagramas.

## Como executar

Precisa de um broker RabbitMQ em `localhost` e de `pip install pika`.

Cada nó recebe o seu id seguido dos vizinhos. Para a topologia de exemplo com 5 nós
(ligações 0–1, 0–3, 0–4, 1–2, 1–3, 1–4, 3–4), um terminal por nó:

```bash
python3 componente.py 0 1 3 4
python3 componente.py 1 0 2 3 4
python3 componente.py 2 1
python3 componente.py 3 0 1 4
python3 componente.py 4 0 1 3
```

Inicie **todos** os nós primeiro e depois envie um único `R` para o nó 0 (mensagem primeiro, destino depois):

```bash
python3 starter.py R 0
```

Mensagens para uma fila que ainda não existe são descartadas pelo exchange padrão, por isso o starter tem que ser o último.

## Saída esperada

O iniciador (nó 0) termina com todos os ids (a ordem pode mudar de uma execução para outra):

```
iniciador: R
I|3 recebida de 3
I|4 recebida de 4
I|1,2 recebida de 1
todas as entidades: 0,3,4,1,2
Terminando
```

Cada nó imprime `Terminando` e encerra sozinho. Nesta execução: 10 `R` + 4 `I` = 14 = 2·7 mensagens.
