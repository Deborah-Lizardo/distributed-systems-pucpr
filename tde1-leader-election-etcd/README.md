# Eleição de líder com etcd

Uma pequena eleição de líder distribuída. Vários processos candidatos começam ao mesmo tempo e
**exatamente um** vira líder. Os outros esperam e, quando o líder sai (ou cai), um deles assume.
Nada fica consultando em loop: a espera é feita com chamadas bloqueantes.

Trabalho individual, nota 10/10.

## Como funciona

Cada candidato tem um id único (`python3 candidato.py A`).

1. **Lock.** O candidato pega um lock distribuído (`eleicao_lider`). Isso evita a condição de corrida entre "ver se já tem líder" e "virar líder".
2. **Verificação.** Ele lê a chave `leader`.
   - **Vazia:** escreve o próprio id em `leader`, ligada a um **lease** (TTL de 3 s), e vira o líder.
   - **Ocupada:** libera o lock e fica **observando** (watch) a chave até chegar um evento de remoção; aí tenta de novo.
3. **Continuar líder.** Uma thread em segundo plano renova o lease e o lock a cada segundo. Se o processo líder morre, as renovações param, o lease expira, a chave some e quem está observando acorda.
4. **Sair.** Quando o líder aperta uma tecla, ele apaga `leader` e libera o lock. Com `Ctrl+C` a mesma limpeza acontece.

Só são usadas as operações básicas do etcd: `get`, `put`, `delete`, `lock`, `lease`, `refresh`, `watch`.

## Como executar

Precisa de um servidor etcd e do cliente Python:

```bash
pip install etcd3
```

(Em versões recentes do Python o `etcd3` pode precisar de `protobuf==3.20.*`.)

Abra um terminal por candidato:

```bash
python3 candidato.py A
python3 candidato.py B
python3 candidato.py C
```

## Exemplo de saída

```
$ python3 candidato.py A        $ python3 candidato.py B
Kandidat A                      Kandidat B
Versuche, die Führung ...       Versuche, die Führung ...
Ich bin der ANFÜHRER!           A ist der Anführer...
Beliebige Taste drücken ...
<enter>
Ende
                                Versuche, die Führung ...
                                Ich bin der ANFÜHRER!
```

As mensagens do programa estão em alemão de propósito.
