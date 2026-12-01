#!/usr/bin/env python3

# Componente - Algoritmo Eco (Wave)
# baseado no template do Prof. Luiz Lima Jr.

from pika import BlockingConnection
from sys import argv
from enum import Enum

if len(argv) < 2:
    print(f"USO: {argv[0]} <id> [<v1> <v2> ...]")
    exit(1)

Estado = Enum('Estado', ['OCIOSO', 'INICIADOR', 'ATIVO', 'OK'])

idx = argv[1]
Nx = argv[2:]
estado = Estado.OCIOSO      # estado inicial

entrada = None              # quem me mandou o 1o R (None = sou o iniciador)
cont = 0                    # quantos vizinhos ja responderam (R ou I)
info = [idx]                # ids coletados (meu id + os I recebidos)

print("meu id =", idx)
print("meus vizinhos =", Nx)

conexao = BlockingConnection()
canal = conexao.channel()

canal.queue_declare(queue=idx, durable=True, auto_delete=True)

# envia mensagem para dest
def envia(msg, dests):
    for dest in dests:
        canal.basic_publish(exchange="",
                            routing_key=dest,
                            body=f"{idx}:{msg}")

# procedimento verifica(): ja ouvi todos os vizinhos?
def verifica():
    global estado
    if cont == len(Nx):
        estado = Estado.OK
        if entrada is None:
            print("todas as entidades:", ",".join(info))
        else:
            envia("I|" + ",".join(info), [entrada])
        canal.stop_consuming()

def recebendo(msg, origem):
    global estado, entrada, cont
    print(f"{msg} recebida de {origem}")
    if estado == Estado.OCIOSO:
        # primeiro R: guarda a entrada e repassa
        entrada = origem
        cont = 1
        estado = Estado.ATIVO
        envia("R", [n for n in Nx if n != origem])
        verifica()
    elif estado == Estado.ATIVO:
        # R ou I de outro vizinho
        cont = cont + 1
        if msg.startswith("I|"):
            info.extend(msg[2:].split(","))
        verifica()

def espontaneamente(msg):
    global estado, entrada, cont
    estado = Estado.INICIADOR
    print("iniciador:", msg)
    entrada = None
    cont = 0
    estado = Estado.ATIVO
    envia("R", Nx)
    verifica()

def callback(canal, metodo, props, corpo):
    partes = corpo.decode().split(":")
    if len(partes) < 2:
        # nao tem origem
        msg = partes[0]
        origem = "STARTER"
    else:
        origem = partes[0]
        msg = partes[1]

    if origem.upper() == "STARTER":
        espontaneamente(msg)
    else:
        recebendo(msg, origem)

canal.basic_consume(queue=idx,
                    on_message_callback=callback,
                    auto_ack=True)

try:
    print(f"{idx}: aguardando mensagens...")
    canal.start_consuming()
except KeyboardInterrupt:
    canal.stop_consuming()

conexao.close()
print("Terminando")
