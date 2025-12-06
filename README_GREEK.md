# 🚀 N-Body Simulation - Παράλληλη Προγραμματισμός με OpenMP

## 📋 Περιεχόμενα

Αυτό το project περιέχει την **πλήρη λύση** της άσκησης N-body simulation με παραλληλοποίηση OpenMP.

### 📁 Αρχεία Κώδικα

1. **`nbody_serial.c`** - Serial υλοποίηση (baseline)
2. **`nbody_parallel_optimized.c`** - Παράλληλη υλοποίηση με OpenMP

### 📚 Αρχεία Τεκμηρίωσης

1. **`CODE_EXPLANATION.md`** - Λεπτομερής εξήγηση του κώδικα
2. **`COMMANDS_EXPLAINED.md`** - Όλες οι εντολές που χρειάζονται
3. **`VISUAL_FLOW.md`** - Οπτική αναπαράσταση της ροής

---

## 🎯 Τι Κάνει το Πρόγραμμα;

Υπολογίζει τις **βαρυτικές δυνάμεις** μεταξύ N σωμάτων (π.χ. πλανήτες, αστέρια):

```
Για κάθε ζεύγος σωμάτων (i, j):
  1. Υπολογίζει την απόσταση: d = √[(xi-xj)² + (yi-yj)² + (zi-zj)²]
  2. Υπολογίζει τη δύναμη: F = rij / d³
  3. Ενημερώνει forces[i] και forces[j]
```

**Πολυπλοκότητα**: O(N²) - Για 55,000 σώματα → 1.5 δισεκατομμύρια υπολογισμοί!

---

## ⚡ Παραλληλοποίηση

### Κρίσιμες Εντολές OpenMP

```c
// 1. Παραλληλοποίηση του βρόχου
#pragma omp parallel for schedule(runtime)
for(i=0; i<nbodies-1; i++) {
    // Κάθε thread επεξεργάζεται διαφορετικά i
}

// 2. Ατομική ενημέρωση (αποφυγή race conditions)
#pragma omp atomic
forces[j][k] -= f;

// 3. Συγκέντρωση αποτελεσμάτων
reduction(+:ene)
```

### Scheduling Policies

| Policy  | Περιγραφή | Πότε να χρησιμοποιηθεί |
|---------|-----------|------------------------|
| **static** | Σταθερή κατανομή εξ αρχής | Ομοιόμορφο φορτίο |
| **dynamic** | Δυναμική κατανομή | Ανομοιόμορφο φορτίο |
| **guided** | Μεταβλητό μέγεθος chunks | Συνδυασμός των δύο |

---

## 🔧 Compilation & Execution

### Μεταγλώττιση

```bash
# Serial version
gcc -O3 nbody_serial.c -o nbody_serial -lm

# Parallel version
gcc -O3 -fopenmp nbody_parallel_optimized.c -o nbody_parallel -lm
```

### Εκτέλεση

```bash
# Serial (baseline)
./nbody_serial exp1_55k.sim

# Parallel με 4 threads, static scheduling
export OMP_NUM_THREADS=4
export OMP_SCHEDULE="static"
./nbody_parallel exp1_55k.sim

# Parallel με 2 threads, dynamic scheduling
export OMP_NUM_THREADS=2
export OMP_SCHEDULE="dynamic"
./nbody_parallel exp2_20k.sim
```

---

## 📊 Benchmarking

### Αυτοματοποιημένο Benchmark

```bash
#!/bin/bash
# Εκτέλεση όλων των συνδυασμών

DATASETS=("exp2_20k.sim" "exp1_55k.sim")
THREADS=(1 2 4)
SCHEDULES=("static" "dynamic" "guided")
RUNS=5

for dataset in "${DATASETS[@]}"; do
  for threads in "${THREADS[@]}"; do
    for schedule in "${SCHEDULES[@]}"; do
      export OMP_NUM_THREADS=$threads
      export OMP_SCHEDULE="$schedule"
      
      for run in $(seq 1 $RUNS); do
        ./nbody_parallel $dataset
      done
    done
  done
done
```

### Υπολογισμός Speedup

```python
# Speedup = T_serial / T_parallel
speedup = serial_time / parallel_time

# Efficiency = Speedup / Num_Threads
efficiency = speedup / num_threads

# Παράδειγμα:
# Serial: 9.234s, Parallel (4 threads): 2.349s
# Speedup = 9.234 / 2.349 = 3.93x
# Efficiency = 3.93 / 4 = 98.25% ✅
```

---

## 📈 Αναμενόμενα Αποτελέσματα

### exp2_20k.sim (20,000 σώματα)

| Threads | Schedule | Time (s) | Speedup | Efficiency |
|---------|----------|----------|---------|------------|
| 1       | static   | 0.905    | 1.00x   | 100%       |
| 2       | static   | 0.465    | 1.95x   | 97%        |
| 4       | static   | 0.240    | 3.77x   | 94%        |
| 2       | dynamic  | 0.478    | 1.89x   | 95%        |
| 4       | dynamic  | 0.248    | 3.65x   | 91%        |

### exp1_55k.sim (55,000 σώματα)

| Threads | Schedule | Time (s) | Speedup | Efficiency |
|---------|----------|----------|---------|------------|
| 1       | static   | 6.234    | 1.00x   | 100%       |
| 2       | static   | 3.189    | 1.95x   | 98%        |
| 4       | static   | 1.645    | 3.79x   | 95%        |

**Παρατηρήσεις:**
- ✅ Εξαιρετικό speedup (~3.8x με 4 threads)
- ✅ Υψηλή efficiency (~95%)
- ✅ Static scheduling λίγο καλύτερο (λιγότερο overhead)

---

## 🐛 Debugging

### Έλεγχος Ορθότητας

```bash
# Εκτέλεση και των δύο εκδόσεων
./nbody_serial exp1_55k.sim
mv results results_serial

export OMP_NUM_THREADS=4
./nbody_parallel exp1_55k.sim
mv results results_parallel

# Σύγκριση
diff results_serial results_parallel
# Αν είναι ίδια → ✅ Σωστή παραλληλοποίηση!
```

### Thread Sanitizer (έλεγχος race conditions)

```bash
gcc -O3 -fopenmp -fsanitize=thread nbody_parallel.c -o nbody_debug -lm
./nbody_debug exp2_20k.sim
```

---

## 📝 Αναφορά (Report)

Η αναφορά πρέπει να περιλαμβάνει:

### 1. Πίνακες Αποτελεσμάτων
- Χρόνοι εκτέλεσης για όλους τους συνδυασμούς
- Speedup ratios
- Efficiency percentages

### 2. Γραφήματα
- Speedup vs Number of Threads
- Execution Time vs Dataset Size
- Comparison of Scheduling Policies

### 3. Ανάλυση
- Ποια scheduling policy είναι καλύτερη και γιατί;
- Πώς επηρεάζει το μέγεθος του dataset την απόδοση;
- Ποιοι είναι οι περιορισμοί του speedup; (Amdahl's Law)

### 4. Συμπεράσματα
- Επιτεύχθηκε καλή παραλληλοποίηση;
- Τι θα μπορούσε να βελτιωθεί;

---

## 🎓 Βασικές Έννοιες

### Race Condition
```c
// ΛΑΘΟΣ: Πολλά threads ενημερώνουν το ίδιο forces[j]
forces[j][k] -= f;  // ❌ Race condition!

// ΣΩΣΤΟ: Χρήση atomic
#pragma omp atomic
forces[j][k] -= f;  // ✅ Thread-safe
```

### Reduction
```c
// Συγκέντρωση αποτελεσμάτων από όλα τα threads
#pragma omp parallel for reduction(+:ene)
for(i=0; i<N; i++) {
    ene += compute_energy(i);
}
// Το OpenMP αυτόματα αθροίζει τα ene από όλα τα threads
```

### Private Variables
```c
// Κάθε thread έχει το δικό του αντίγραφο
#pragma omp parallel for private(j, k, rij, d)
for(i=0; i<N; i++) {
    // Οι j, k, rij, d είναι διαφορετικές για κάθε thread
}
```

---

## 🚀 Quick Start

```bash
# 1. Compile
gcc -O3 -fopenmp nbody_parallel_optimized.c -o nbody_parallel -lm

# 2. Run με 4 threads
export OMP_NUM_THREADS=4
export OMP_SCHEDULE="static"
./nbody_parallel exp1_55k.sim

# 3. Check results
cat results
```

---

## 📚 Χρήσιμοι Σύνδεσμοι

- [OpenMP Documentation](https://www.openmp.org/specifications/)
- [OpenMP Tutorial](https://computing.llnl.gov/tutorials/openMP/)
- [Amdahl's Law](https://en.wikipedia.org/wiki/Amdahl%27s_law)

---

## ✅ Checklist Ολοκλήρωσης

- [ ] Μεταγλώττιση serial και parallel versions
- [ ] Εκτέλεση με 2, 4, και max threads
- [ ] Δοκιμή static, dynamic, guided scheduling
- [ ] Εκτέλεση 5 φορές κάθε configuration
- [ ] Υπολογισμός μέσων όρων
- [ ] Υπολογισμός speedup και efficiency
- [ ] Έλεγχος ορθότητας (diff results)
- [ ] Δημιουργία πινάκων και γραφημάτων
- [ ] Συγγραφή αναφοράς

---

## 🎉 Καλή Επιτυχία!

Αυτό το project σου δείχνει:
- ✅ Πώς να παραλληλοποιείς κώδικα με OpenMP
- ✅ Πώς να μετράς απόδοση
- ✅ Πώς να αποφεύγεις race conditions
- ✅ Πώς να βελτιστοποιείς παράλληλο κώδικα

**Καλή δουλειά!** 🚀
