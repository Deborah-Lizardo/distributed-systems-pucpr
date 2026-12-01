#!/usr/bin/env python3

import sys
import time
import threading
import etcd3

etcd = etcd3.client()

pk_id = sys.argv[1]
leader_key = "leader"
lock = etcd.lock("eleicao_lider", ttl=3)

sou_lider = False
parar = threading.Event()


def manter_lease_e_lock(lease):
    while not parar.is_set():
        lease.refresh()
        lock.refresh()
        time.sleep(1)


def aguardar_input_para_terminar():
    input()
    parar.set()


def tornar_se_lider():
    global sou_lider

    lease = etcd.lease(3)
    etcd.put(leader_key, pk_id, lease=lease.id)
    sou_lider = True

    print("Ich bin der ANFÜHRER!")
    print("Beliebige Taste drücken zum Beenden")

    thread_lease = threading.Thread(
        target=manter_lease_e_lock, args=(lease,), daemon=True
    )
    thread_lease.start()

    thread_input = threading.Thread(
        target=aguardar_input_para_terminar, daemon=True
    )
    thread_input.start()
    parar.wait()


def aguardar_lider_atual(valor_lider):
    print(f"{valor_lider.decode()} ist der Anführer...")

    evento_mudou = threading.Event()
    events_iterator, cancel = etcd.watch(leader_key)

    def observar():
        for evento in events_iterator:
            if isinstance(evento, etcd3.events.DeleteEvent):
                evento_mudou.set()
                break
        cancel()

    t = threading.Thread(target=observar, daemon=True)
    t.start()

    evento_mudou.wait()  # bloqueia até a chave ser removida (líder caiu/saiu)


def main():
    print(f"Kandidat {pk_id}")
    print("Versuche, die Führung zu übernehmen...")

    try:
        while True:
            lock.acquire()  # bloqueia até conseguir o lock (sem espera ocupada)

            valor, _ = etcd.get(leader_key)

            if valor is None:
                tornar_se_lider()
                break
            else:
                lider_atual = valor
                lock.release()
                aguardar_lider_atual(lider_atual)
                print("Versuche, die Führung zu übernehmen...")

    except KeyboardInterrupt:
        pass
    finally:
        if sou_lider:
            etcd.delete(leader_key)
        try:
            if lock.is_acquired():
                lock.release()
        except Exception:
            pass
        print("Ende")

if __name__ == "__main__":
    main()