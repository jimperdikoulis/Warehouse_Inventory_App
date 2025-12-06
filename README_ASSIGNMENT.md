# N-Body Parallel Programming Assignment

## Περιγραφή Άσκησης

Αυτή η άσκηση αφορά την παραλληλοποίηση ενός προγράμματος υπολογισμού βαρυτικών δυνάμεων μεταξύ N σωμάτων (N-body simulation) χρησιμοποιώντας OpenMP.

## Αρχεία

- `nbody_serial.c` - Η αρχική σειριακή υλοποίηση
- `nbody_parallel.c` - Η παράλληλη υλοποίηση με OpenMP
- `exp2_20k.sim` - Αρχείο εισόδου με 20,000 σώματα
- `exp1_55k.sim` - Αρχείο εισόδου με 55,000 σώματα

## Scripts

- `compile.sh` - Compilation των προγραμμάτων
- `run_benchmarks.sh` - Εκτέλεση benchmarks
- `analyze_results.py` - Ανάλυση αποτελεσμάτων

## Οδηγίες Εκτέλεσης

### 1. Compilation

```bash
chmod +x compile.sh
./compile.sh
```

### 2. Εκτέλεση Benchmarks

```bash
chmod +x run_benchmarks.sh
./run_benchmarks.sh
```

Αυτό θα εκτελέσει:
- Serial version (baseline)
- Parallel versions με 2 και 4 threads
- Τρία scheduling policies: static, dynamic, guided
- 5 εκτελέσεις για κάθε διαμόρφωση

### 3. Ανάλυση Αποτελεσμάτων

```bash
chmod +x analyze_results.py
./analyze_results.py
```

## Τεχνική Υλοποίηση

### Στρατηγική Παραλληλοποίησης

Η παραλληλοποίηση γίνεται στον εξωτερικό βρόχο του υπολογισμού δυνάμεων:

```c
#pragma omp parallel for private(j, k, rij, d, d2, d3) reduction(+:ene) schedule(runtime)
for(i=0; i<nbodies-1; i++) {
    for(j=i+1; j<nbodies; j++) {
        // Υπολογισμός δυνάμεων
    }
}
```

### Βασικά Σημεία

1. **Reduction για την ενέργεια**: Χρήση `reduction(+:ene)` για ασφαλή άθροιση
2. **Atomic operations**: Χρήση `#pragma omp atomic` για το `forces[j]` που μπορεί να προσπελαστεί από πολλά threads
3. **Runtime scheduling**: Χρήση `schedule(runtime)` για δυναμική επιλογή policy μέσω `OMP_SCHEDULE`

### Scheduling Policies

- **static**: Στατική κατανομή iterations σε threads
- **dynamic**: Δυναμική κατανομή με load balancing
- **guided**: Προοδευτικά μικρότερα chunks για καλύτερο load balancing

## Αναμενόμενα Αποτελέσματα

Θα πρέπει να παρατηρήσετε:
- Speedup με την αύξηση των threads
- Διαφορές στην απόδοση μεταξύ scheduling policies
- Καλύτερη απόδοση στο μεγαλύτερο dataset (55k)

## Παράδοση

Η αναφορά θα πρέπει να περιλαμβάνει:
1. Πίνακες με χρόνους εκτέλεσης
2. Υπολογισμούς speedup και efficiency
3. Γραφήματα σύγκρισης
4. Ανάλυση αποτελεσμάτων
5. Συμπεράσματα

## Απαιτήσεις Συστήματος

- GCC με υποστήριξη OpenMP
- Python 3 (για ανάλυση)
- Linux/Unix environment
