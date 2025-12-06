# Οπτική Ροή της Άσκησης N-Body

```
┌─────────────────────────────────────────────────────────────────┐
│                    ΑΡΧΙΚΑ ΔΕΔΟΜΕΝΑ                              │
│  exp1_55k.sim (55,000 σώματα) | exp2_20k.sim (20,000 σώματα)   │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                  ΜΕΤΑΓΛΩΤΤΙΣΗ (Compilation)                     │
│                                                                 │
│  Serial:    gcc -O3 nbody.c -o nbody_serial -lm               │
│  Parallel:  gcc -O3 -fopenmp nbody_parallel.c -o nbody_parallel│
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                  ΕΚΤΕΛΕΣΗ (Execution)                           │
│                                                                 │
│  ┌──────────────┐         ┌──────────────────────────────┐    │
│  │   SERIAL     │         │        PARALLEL              │    │
│  │              │         │                              │    │
│  │ 1 Thread     │         │  OMP_NUM_THREADS = 2, 4, max │    │
│  │              │         │  OMP_SCHEDULE = static,      │    │
│  │              │         │                 dynamic,     │    │
│  │              │         │                 guided       │    │
│  └──────┬───────┘         └──────────┬───────────────────┘    │
│         │                            │                         │
│         │  Baseline Time             │  Parallel Times         │
│         │  (για σύγκριση)            │  (για speedup)          │
└─────────┴────────────────────────────┴─────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│              ΜΕΤΡΗΣΗ ΑΠΟΔΟΣΗΣ (Benchmarking)                   │
│                                                                 │
│  Για κάθε συνδυασμό:                                           │
│  ┌──────────────────────────────────────────────────┐          │
│  │ Dataset × Threads × Schedule × 5 Runs            │          │
│  │                                                   │          │
│  │ exp2_20k.sim  ×  2 threads  ×  static   × 5 runs │          │
│  │ exp2_20k.sim  ×  2 threads  ×  dynamic  × 5 runs │          │
│  │ exp2_20k.sim  ×  2 threads  ×  guided   × 5 runs │          │
│  │ exp2_20k.sim  ×  4 threads  ×  static   × 5 runs │          │
│  │ ...                                               │          │
│  │ exp1_55k.sim  ×  max threads × guided   × 5 runs │          │
│  └──────────────────────────────────────────────────┘          │
│                                                                 │
│  Αποτέλεσμα: benchmark_results.csv                             │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                ΑΝΑΛΥΣΗ (Analysis)                               │
│                                                                 │
│  Για κάθε configuration:                                       │
│  ┌──────────────────────────────────────────────────┐          │
│  │ 1. Υπολογισμός Μέσου Όρου (5 runs)              │          │
│  │    avg_time = (t1 + t2 + t3 + t4 + t5) / 5      │          │
│  │                                                   │          │
│  │ 2. Υπολογισμός Speedup                           │          │
│  │    speedup = T_serial / T_parallel               │          │
│  │                                                   │          │
│  │ 3. Υπολογισμός Efficiency                        │          │
│  │    efficiency = speedup / num_threads            │          │
│  └──────────────────────────────────────────────────┘          │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                  ΑΝΑΦΟΡΑ (Report)                               │
│                                                                 │
│  Πίνακες με:                                                   │
│  • Χρόνους εκτέλεσης                                           │
│  • Speedup ratios                                              │
│  • Efficiency percentages                                      │
│  • Σύγκριση scheduling policies                                │
│  • Γραφήματα απόδοσης                                          │
└─────────────────────────────────────────────────────────────────┘
```

---

## Λεπτομερής Ροή Παραλληλοποίησης

```
SERIAL EXECUTION (1 Thread)
═══════════════════════════════════════════════════════════════

Thread 0: ████████████████████████████████████████████ (100%)
          Processes all i from 0 to N-1

Time: T_serial


PARALLEL EXECUTION (4 Threads, Static Scheduling)
═══════════════════════════════════════════════════════════════

Thread 0: ██████████ (25% of work)  ← i = 0 to N/4
Thread 1: ██████████ (25% of work)  ← i = N/4 to N/2
Thread 2: ██████████ (25% of work)  ← i = N/2 to 3N/4
Thread 3: ██████████ (25% of work)  ← i = 3N/4 to N

Time: T_parallel ≈ T_serial / 4 (ideal)


PARALLEL EXECUTION (4 Threads, Dynamic Scheduling)
═══════════════════════════════════════════════════════════════

Thread 0: ███ ██ ████ ██  (gets work dynamically)
Thread 1: ████ ███ ██ ███ (gets work dynamically)
Thread 2: ██ ████ ███ ██  (gets work dynamically)
Thread 3: ███ ██ ████ ███ (gets work dynamically)

Better load balancing, but more overhead
```

---

## Ροή Δεδομένων στον Κώδικα

```
INPUT FILE (exp1_55k.sim)
│
├─ Line 1: 55000 (number of bodies)
├─ Line 2: x1 y1 z1 (position of body 1)
├─ Line 3: x2 y2 z2 (position of body 2)
│  ...
└─ Line 55001: x55000 y55000 z55000

         ↓ fscanf()

MEMORY ARRAYS
│
├─ pos[55000][3]     ← Positions (x, y, z)
└─ forces[55000][3]  ← Forces (fx, fy, fz) [initialized to 0]

         ↓ Parallel Loop

COMPUTATION (for each pair i, j)
│
├─ Calculate distance: d = sqrt((xi-xj)² + (yi-yj)² + (zi-zj)²)
├─ Calculate force: F = rij / d³
├─ Update forces[i] += F
└─ Update forces[j] -= F  ← ATOMIC (race condition!)

         ↓ fprintf()

OUTPUT FILE (results)
│
├─ Line 1: Energy: -12345.678
├─ Line 2: fx1 fy1 fz1 (force on body 1)
├─ Line 3: fx2 fy2 fz2 (force on body 2)
│  ...
└─ Line 55001: fx55000 fy55000 fz55000
```

---

## Χρονική Ροή Benchmark

```
START
  │
  ├─ Run 1: ████████ → 2.345s
  ├─ Run 2: ████████ → 2.367s
  ├─ Run 3: ████████ → 2.334s
  ├─ Run 4: ████████ → 2.356s
  └─ Run 5: ████████ → 2.341s
  │
  ↓ Calculate Average
  │
  Average: 2.349s
  │
  ↓ Compare with Serial
  │
  Serial Time: 9.234s
  Speedup: 9.234 / 2.349 = 3.93x
  Efficiency: 3.93 / 4 = 98.25%
  │
END
```

---

## Δομή Αρχείων Έργου

```
project/
│
├── nbody_serial.c              ← Serial implementation
├── nbody_parallel.c            ← Parallel implementation (OpenMP)
│
├── exp1_55k.sim                ← Input: 55,000 bodies
├── exp2_20k.sim                ← Input: 20,000 bodies
│
├── compile.sh                  ← Compilation script
├── benchmark.sh                ← Automated benchmarking
├── analyze_results.py          ← Results analysis
│
├── results                     ← Output: forces and energy
├── benchmark_results.csv       ← Benchmark data
│
└── report.pdf                  ← Final report with:
                                   • Tables
                                   • Graphs
                                   • Analysis
```

---

## Κρίσιμα Σημεία Παραλληλοποίησης

```
┌─────────────────────────────────────────────────────────┐
│  ΠΡΟΒΛΗΜΑ: Race Condition στο forces[j]                │
│                                                         │
│  Thread 1: forces[5][0] -= f1  ┐                       │
│  Thread 2: forces[5][0] -= f2  ├─ CONFLICT!            │
│  Thread 3: forces[5][0] -= f3  ┘                       │
│                                                         │
│  ΛΥΣΗ: #pragma omp atomic                              │
│        Εξασφαλίζει ατομική ενημέρωση                   │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  ΠΡΟΒΛΗΜΑ: Συγκέντρωση ενέργειας από όλα τα threads   │
│                                                         │
│  Thread 1: ene += e1  ┐                                │
│  Thread 2: ene += e2  ├─ Πρέπει να αθροιστούν          │
│  Thread 3: ene += e3  ┘                                │
│                                                         │
│  ΛΥΣΗ: reduction(+:ene)                                │
│        Αυτόματη συγκέντρωση αποτελεσμάτων              │
└─────────────────────────────────────────────────────────┘
```

---

## Αναμενόμενα Αποτελέσματα

```
┌──────────────┬─────────┬──────────┬─────────┬────────────┐
│   Dataset    │ Threads │ Schedule │  Time   │  Speedup   │
├──────────────┼─────────┼──────────┼─────────┼────────────┤
│ exp2_20k.sim │    1    │  static  │ 0.905s  │   1.00x    │
│ exp2_20k.sim │    2    │  static  │ 0.465s  │   1.95x    │
│ exp2_20k.sim │    4    │  static  │ 0.240s  │   3.77x    │
│ exp2_20k.sim │    2    │  dynamic │ 0.478s  │   1.89x    │
│ exp2_20k.sim │    4    │  dynamic │ 0.248s  │   3.65x    │
│ exp1_55k.sim │    1    │  static  │ 6.234s  │   1.00x    │
│ exp1_55k.sim │    2    │  static  │ 3.189s  │   1.95x    │
│ exp1_55k.sim │    4    │  static  │ 1.645s  │   3.79x    │
└──────────────┴─────────┴──────────┴─────────┴────────────┘

Παρατηρήσεις:
• Speedup ~2x με 2 threads (καλό!)
• Speedup ~3.7x με 4 threads (πολύ καλό! ~93% efficiency)
• Static scheduling λίγο καλύτερο από dynamic (λιγότερο overhead)
```

Αυτή είναι η **πλήρης οπτική ροή** της άσκησης! 🚀
