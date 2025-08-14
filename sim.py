#23BCT0091 Shreeyash Ugale
import random
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime

LOG_FILE = "simulation_log.txt"

def log(line):
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")

class Req:
    def __init__(self, NN, Ts_Rq, Req_no, Msg_no):
        self.NN = NN
        self.Ts_Rq = Ts_Rq
        self.Req_no = Req_no
        self.Msg_no = Msg_no

class ReqLL:
    def __init__(self, R):
        self.R = R
        self.next = None

class LinkedList:
    def __init__(self):
        self.Start = None
        self.length = 0
    def insert_sorted(self, R):
        node = ReqLL(R)
        if self.Start is None or R.Ts_Rq < self.Start.R.Ts_Rq:
            node.next = self.Start
            self.Start = node
        else:
            cur = self.Start
            while cur.next and cur.next.R.Ts_Rq <= R.Ts_Rq:
                cur = cur.next
            node.next = cur.next
            cur.next = node
        self.length += 1

def simulate(N, k, T=1000, log_events=True):
    timeline = LinkedList()
    throughput = 0

    if log_events:
        log(f"[{datetime.now().isoformat(timespec='seconds')}] RUN START N={N}, k={k}")

    # seed first attempts
    for i in range(1, N+1):
        timeline.insert_sorted(Req(i, random.randint(1, T), 1, 1))

    while timeline.Start and timeline.Start.R.Ts_Rq <= T:
        Tc = timeline.Start.R.Ts_Rq
        same_slot = []
        cur = timeline.Start
        while cur and cur.R.Ts_Rq == Tc:
            same_slot.append(cur.R)
            cur = cur.next
        timeline.Start = cur
        timeline.length -= len(same_slot)

         # success
        if len(same_slot) == 1: 
            r = same_slot[0]
            throughput += 1
            if log_events and Tc%500==0: # reduce logging
                log(f"  Slot {Tc}: SUCCESS node={r.NN} msg={r.Msg_no} attempt={r.Req_no}")
            if r.Msg_no < k and Tc < T:
                timeline.insert_sorted(Req(r.NN, random.randint(Tc+1, T), 1, r.Msg_no+1))
         # collision
        else: 
            if log_events and Tc%500==0: # reduce logging
                log(f"  Slot {Tc}: COLLISION nodes={[r.NN for r in same_slot]}")
            for r in same_slot:
                if Tc < T:
                    timeline.insert_sorted(Req(r.NN, random.randint(Tc+1, T), r.Req_no+1, r.Msg_no))

    if log_events:
        log(f"[{datetime.now().isoformat(timespec='seconds')}] RUN END throughput={throughput}")
    return throughput

if __name__ == "__main__":
    with open(LOG_FILE, "w") as f:
        f.write("BCSE308P Assessment 2: Simulation Log - Shreeyash Ugale 23BCT0091 - Reduced Logs\n")

    # parameters
    N_vals = [10, 25, 50, 100, 200, 400]
    k_vals = [1, 2, 3, 5, 10, 20]

    results = []
    for N in N_vals:
        for k in k_vals:
            total = 0
            trials = 30
            for _ in range(trials):
                total += simulate(N, k)
            avg_thr = total / trials
            results.append({"N": N, "k": k, "throughput": avg_thr})
            log(f"AVG N={N} k={k} throughput={avg_thr:.2f} over {trials} trials")

    df = pd.DataFrame(results)

    # Plot Throughput vs N
    thr_vs_N = df.pivot(index="N", columns="k", values="throughput")
    plt.figure(figsize=(8,5))
    for k in k_vals:
        plt.plot(thr_vs_N.index, thr_vs_N[k], marker="o", label=f"k={k}")
    plt.xlabel("N (nodes)")
    plt.ylabel("Throughput")
    plt.title("Throughput vs N (collision + retry)")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.show()

    # Plot Throughput vs k
    thr_vs_k = df.pivot(index="k", columns="N", values="throughput")
    plt.figure(figsize=(8,5))
    for N in N_vals:
        plt.plot(thr_vs_k.index, thr_vs_k[N], marker="o", label=f"N={N}")
    plt.xlabel("k (messages/node/day)")
    plt.ylabel("Throughput")
    plt.title("Throughput vs k (collision + retry)")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.show()

    print(f"Done. Logs written to {LOG_FILE}")
