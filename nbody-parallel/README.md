# N-Body Simulation - OpenMP Parallelization

## Περιγραφή Άσκησης

Αυτή η εργασία υλοποιεί την παραλληλοποίηση του υπολογισμού βαρυτικών δυνάμεων για N σώματα σε τρισδιάστατο χώρο χρησιμοποιώντας OpenMP.

## Δομή Έργου

```
nbody-parallel/
├── src/
│   ├── nbody.c                 # Σειριακή υλοποίηση (αρχική)
│   ├── nbody_parallel.c        # Παράλληλη με static scheduling
│   ├── nbody_dynamic.c         # Παράλληλη με dynamic scheduling
│   └── nbody_guided.c          # Παράλληλη με guided scheduling
├── data/
│   ├── exp1_55k.sim           # Dataset με 55,000 σωματίδια
│   └── exp2_20k.sim           # Dataset με 20,000 σωματίδια
├── results/                    # Αποτελέσματα πειραμάτων
├── Makefile                    # Σύστημα μεταγλώττισης
├── run_experiments.sh          # Script για αυτόματα πειράματα
├── generate_report.py          # Δημιουργία αναφοράς επιδόσεων
└── README.md                   # Αυτό το αρχείο
```

## Μεταγλώττιση

### Προαπαιτούμενα
- GCC compiler με υποστήριξη OpenMP
- Make utility
- Python 3 (για την δημιουργία αναφορών)

### Εντολές Μεταγλώττισης

```bash
# Μεταγλώττιση όλων των εκδόσεων
make all

# Μεταγλώττιση μόνο της σειριακής έκδοσης
make serial

# Μεταγλώττιση μόνο των παράλληλων εκδόσεων
make parallel

# Καθαρισμός
make clean
```

## Εκτέλεση

### Χειροκίνητη Εκτέλεση

```bash
# Σειριακή έκδοση
./nbody_serial data/exp2_20k.sim

# Παράλληλες εκδόσεις (ορίστε αριθμό threads)
export OMP_NUM_THREADS=4
./nbody_static data/exp2_20k.sim
./nbody_dynamic data/exp2_20k.sim
./nbody_guided data/exp2_20k.sim
```

### Αυτόματα Πειράματα

```bash
# Εκτέλεση πλήρους σειράς πειραμάτων (5 επαναλήψεις ανά διαμόρφωση)
./run_experiments.sh
```

Το script θα:
1. Εκτελέσει τη σειριακή έκδοση για baseline
2. Εκτελέσει όλες τις παράλληλες εκδόσεις με 1, 2, 4, και 8 threads
3. Θα δοκιμάσει και τα δύο datasets (20k και 55k)
4. Θα υπολογίσει μέσους όρους από 5 εκτελέσεις
5. Θα δημιουργήσει αναφορά επιδόσεων

## Τεχνική Υλοποίηση

### Στρατηγική Παραλληλοποίησης

Η παραλληλοποίηση επικεντρώνεται στον κύριο βρόχο υπολογισμού δυνάμεων:

```c
#pragma omp parallel
{
    double local_ene = 0.0;
    double (*local_forces)[3] = calloc(nbodies, sizeof(*local_forces));
    
    #pragma omp for private(j, k, rij, d, d2, d3) schedule(static/dynamic/guided)
    for(i=0; i<nbodies; ++i){
        for(j=i+1; j<nbodies; ++j) {
            // Υπολογισμός δυνάμεων
            ...
        }
    }
    
    // Συνδυασμός τοπικών αποτελεσμάτων
    #pragma omp critical
    {
        for(i=0; i<nbodies; ++i) {
            for(k=0; k<3; ++k) {
                forces[i][k] += local_forces[i][k];
            }
        }
        ene += local_ene;
    }
    
    free(local_forces);
}
```

### Βασικά Χαρακτηριστικά

1. **Thread-Local Storage**: Κάθε thread χρησιμοποιεί τοπικό πίνακα δυνάμεων για να αποφύγει race conditions
2. **Critical Section**: Συνδυασμός αποτελεσμάτων στο τέλος με critical section
3. **Scheduling Policies**:
   - **Static**: Στατική κατανομή επαναλήψεων (καλύτερο για ομοιόμορφο φορτίο)
   - **Dynamic**: Δυναμική κατανομή (καλύτερο για ανομοιόμορφο φορτίο)
   - **Guided**: Προσαρμοστική κατανομή (συμβιβασμός μεταξύ static και dynamic)

## Επαλήθευση Ορθότητας

Τα αποτελέσματα των παράλληλων εκδόσεων συγκρίνονται με τη σειριακή έκδοση:

```bash
# Εκτέλεση και σύγκριση
./nbody_serial data/exp2_20k.sim
cp results results_serial.txt

export OMP_NUM_THREADS=4
./nbody_static data/exp2_20k.sim

# Σύγκριση αποτελεσμάτων
diff results_serial.txt results
```

## Μετρήσεις Επιδόσεων

Οι μετρήσεις περιλαμβάνουν:
- **Χρόνος Εκτέλεσης**: Μόνο ο χρόνος υπολογισμού (χωρίς I/O)
- **Speedup**: Λόγος χρόνου σειριακής προς παράλληλη εκτέλεση
- **Efficiency**: (Speedup / Αριθμός Threads) × 100%

## Σημειώσεις

### Περιορισμοί Επιδόσεων

Η τρέχουσα υλοποίηση μπορεί να έχει περιορισμένο speedup λόγω:
1. **Critical Section Overhead**: Ο συνδυασμός αποτελεσμάτων δημιουργεί σημείο συγχρονισμού
2. **Memory Overhead**: Κάθε thread δεσμεύει επιπλέον μνήμη για τοπικούς πίνακες
3. **Load Imbalance**: Ο εξωτερικός βρόχος έχει μειούμενο φορτίο εργασίας

### Πιθανές Βελτιώσεις

1. **Reduction Clause**: Χρήση OpenMP reduction για πιο αποδοτικό συνδυασμό
2. **Collapse Directive**: Παραλληλοποίηση και των δύο βρόχων
3. **SIMD**: Χρήση vectorization για επιπλέον επιτάχυνση
4. **Tiling**: Βελτίωση locality για καλύτερη χρήση cache

## Συγγραφέας

Εργαστηριακή Άσκηση 2 - Παράλληλα Συστήματα & Προγραμματισμός
Πανεπιστήμιο Πελοποννήσου
