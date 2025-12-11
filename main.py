"""
Simulação + Geração de Gráficos (Matplotlib)
--------------------------------------------

Gera automaticamente os gráficos:
- grafico_aat.png
- grafico_pagefault.png
- grafico_tlb.png

E exibe TODOS os gráficos de uma só vez.
"""

import random
import matplotlib.pyplot as plt
from collections import OrderedDict

# ---------- CONFIGURAÇÕES DA SIMULAÇÃO ----------
NUM_ACCESSES = 200_000
VIRTUAL_PAGES = 10_000
WORKING_SET = 500
TLB_SIZE = 128
RESIDENT_SET_SIZE = 1000
PAGE_WALK_COST_PER_LEVEL = 50.0
TLB_HIT_TIME = 10.0
MEMORY_ACCESS_TIME = 100.0
PAGE_IN_COST = 100_000.0
MONOLITHIC_PF_OVERHEAD = 5_000.0
MICROKERNEL_EXTRA_IPC = 20_000.0

# --------------------------------------------------

def generate_references(num_accesses, virtual_pages, working_set):
    ws_pages = random.sample(range(virtual_pages), working_set)
    refs = []
    for _ in range(num_accesses):
        if random.random() < 0.80:
            refs.append(random.choice(ws_pages))
        else:
            refs.append(random.randrange(virtual_pages))
    return refs


class TLB:
    def __init__(self, size):
        self.size = size
        self.od = OrderedDict()
        self.hits = 0
        self.accesses = 0

    def access(self, page):
        self.accesses += 1
        if page in self.od:
            self.od.move_to_end(page)
            self.hits += 1
            return True
        else:
            self.od[page] = True
            if len(self.od) > self.size:
                self.od.popitem(last=False)
            return False

    def hit_rate(self):
        return self.hits / self.accesses if self.accesses else 0.0



class ResidentSet:
    def __init__(self, size):
        self.size = size
        self.od = OrderedDict()
        self.page_faults = 0
        self.accesses = 0

    def access(self, page):
        self.accesses += 1
        if page in self.od:
            self.od.move_to_end(page)
            return True
        else:
            self.page_faults += 1
            self.od[page] = True
            if len(self.od) > self.size:
                self.od.popitem(last=False)
            return False

    def page_fault_rate(self):
        return self.page_faults / self.accesses if self.accesses else 0.0



def simulate(levels):
    refs = generate_references(NUM_ACCESSES, VIRTUAL_PAGES, WORKING_SET)
    
    def run_sim(kernel_extra):
        tlb = TLB(TLB_SIZE)
        rs = ResidentSet(RESIDENT_SET_SIZE)
        total_time = 0.0

        for page in refs:
            if tlb.access(page):
                total_time += TLB_HIT_TIME + MEMORY_ACCESS_TIME
            else:
                total_time += levels * PAGE_WALK_COST_PER_LEVEL
                in_ram = rs.access(page)
                if not in_ram:
                    total_time += PAGE_IN_COST + MONOLITHIC_PF_OVERHEAD + kernel_extra
                total_time += MEMORY_ACCESS_TIME

        return total_time / NUM_ACCESSES, rs.page_fault_rate(), tlb.hit_rate()

    # MONOLÍTICO
    aat_mono, pf_mono, tlb_mono = run_sim(kernel_extra=0)

    # MICROKERNEL
    aat_micro, pf_micro, tlb_micro = run_sim(kernel_extra=MICROKERNEL_EXTRA_IPC)

    return {
        "levels": levels,
        "aat_monolithic": aat_mono,
        "aat_microkernel": aat_micro,
        "pagefault_monolithic": pf_mono,
        "pagefault_microkernel": pf_micro,
        "tlb_monolithic": tlb_mono,
        "tlb_microkernel": tlb_micro
    }


# ------------------ EXECUÇÃO DA SIMULAÇÃO ------------------

if __name__ == "__main__":
    random.seed(42)

    levels_list = [1, 2, 3, 4]
    results = [simulate(L) for L in levels_list]

    lv = levels_list
    aat_m = [r["aat_monolithic"] for r in results]
    aat_u = [r["aat_microkernel"] for r in results]
    pf_m = [r["pagefault_monolithic"] for r in results]
    pf_u = [r["pagefault_microkernel"] for r in results]
    tlb_m = [r["tlb_monolithic"] for r in results]
    tlb_u = [r["tlb_microkernel"] for r in results]

    # ----------- IMPRIMIR RESULTADOS NO TERMINAL -----------
    print("\n" + "="*80)
    print("RESULTADOS DA SIMULAÇÃO")
    print("="*80)
    print(f"{'Níveis':<10} {'AAT Monolítico (ns)':<25} {'AAT Microkernel (ns)':<25}")
    print("-"*80)
    for i, r in enumerate(results):
        print(f"{r['levels']:<10} {r['aat_monolithic']:<25.2f} {r['aat_microkernel']:<25.2f}")
    
    print("\n" + "-"*80)
    print(f"{'Níveis':<10} {'Page Fault Monolítico':<30} {'Page Fault Microkernel':<30}")
    print("-"*80)
    for i, r in enumerate(results):
        print(f"{r['levels']:<10} {r['pagefault_monolithic']:<30.6f} {r['pagefault_microkernel']:<30.6f}")
    
    print("\n" + "-"*80)
    print(f"{'Níveis':<10} {'TLB Hit Monolítico':<30} {'TLB Hit Microkernel':<30}")
    print("-"*80)
    for i, r in enumerate(results):
        print(f"{r['levels']:<10} {r['tlb_monolithic']:<30.6f} {r['tlb_microkernel']:<30.6f}")
    print("="*80 + "\n")

    # ----------- GRÁFICO AAT -----------
    plt.figure()
    plt.plot(lv, aat_m, marker='o', label="AAT Monolítico")
    plt.plot(lv, aat_u, marker='o', label="AAT Microkernel")
    plt.xlabel("Níveis de Paginação")
    plt.ylabel("AAT (ns)")
    plt.title("Tempo Médio de Acesso × Níveis de Page Table")
    plt.legend()
    plt.grid(True)
    plt.savefig("grafico_aat.png")

    # ----------- GRÁFICO PAGE FAULT -----------
    plt.figure()
    plt.plot(lv, pf_m, marker='o', label="Page Fault Monolítico")
    plt.plot(lv, pf_u, marker='o', label="Page Fault Microkernel")
    plt.xlabel("Níveis de Paginação")
    plt.ylabel("Taxa de Page Fault")
    plt.title("Page Fault Rate × Níveis de Page Table")
    plt.legend()
    plt.grid(True)
    plt.savefig("grafico_pagefault.png")

    # ----------- GRÁFICO TLB HIT RATE -----------
    plt.figure()
    plt.plot(lv, tlb_m, marker='o', label="TLB Hit Monolítico")
    plt.plot(lv, tlb_u, marker='o', label="TLB Hit Microkernel")
    plt.xlabel("Níveis de Paginação")
    plt.ylabel("TLB Hit Rate")
    plt.title("Taxa de TLB Hit × Níveis de Page Table")
    plt.legend()
    plt.grid(True)
    plt.savefig("grafico_tlb.png")

    # ---- MOSTRAR TODOS DE UMA VEZ ----
    plt.show()

    print("\nSimulação concluída!")
    print("Gráficos gerados e exibidos simultaneamente:")
    print(" - grafico_aat.png")
    print(" - grafico_pagefault.png")
    print(" - grafico_tlb.png")
