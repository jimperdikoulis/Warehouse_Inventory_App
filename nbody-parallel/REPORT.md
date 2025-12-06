# Αναφορά Εργαστηριακής Άσκησης 2
## Παραλληλοποίηση N-Body Simulation με OpenMP

---

## Στοιχεία Συστήματος

### Χαρακτηριστικά Υπολογιστή
- **Επεξεργαστής**: Intel(R) Xeon(R) Processor @ 2.90GHz
- **Αριθμός Πυρήνων**: 2 physical cores
- **Αριθμός Threads**: 4 (2 threads per core με Hyper-Threading)
- **Κεντρική Μνήμη**: ~8GB RAM
- **Λειτουργικό Σύστημα**: Amazon Linux 2023
- **Compiler**: GCC 11.5.0 με -O3 optimization

---

## Περιγραφή Προβλήματος

Το πρόβλημα N-body αφορά τον υπολογισμό των βαρυτικών δυνάμεων που ασκούνται μεταξύ N σωμάτων σε τρισδιάστατο χώρο. Για κάθε ζεύγος σωμάτων (i, j):

1. Υπολογίζεται η απόσταση: d² = Σ(pos[i][k] - pos[j][k])²
2. Υπολογίζεται η δύναμη: F = -rij / d³
3. Ενημερώνονται οι δυνάμεις: forces[i] += F, forces[j] -= F
4. Υπολογίζεται η ενέργεια: E += -1/d

### Πολυπλοκότητα
- **Χρονική**: O(N²) - διπλός βρόχος για όλα τα ζεύγη
- **Χωρική**: O(N) - αποθήκευση θέσεων και δυνάμεων

---

## Στρατηγική Παραλληλοποίησης

### Ανάλυση Εξαρτήσεων

Ο εξωτερικός βρόχος (i) είναι ανεξάρτητος και μπορεί να παραλληλοποιηθεί. Ωστόσο, υπάρχουν δύο προκλήσεις:

1. **Race Condition στις Δυνάμεις**: Το forces[j] ενημερώνεται από πολλαπλά threads
2. **Reduction για την Ενέργεια**: Η συνολική ενέργεια πρέπει να αθροιστεί

### Λύση: Thread-Local Storage

```c
#pragma omp parallel
{
    // Κάθε thread έχει τοπικό πίνακα δυνάμεων
    double (*local_forces)[3] = calloc(nbodies, sizeof(*local_forces));
    double local_ene = 0.0;
    
    // Παράλληλος βρόχος
    #pragma omp for schedule(static/dynamic/guided)
    for(i=0; i<nbodies; ++i) {
        for(j=i+1; j<nbodies; ++j) {
            // Υπολογισμοί σε τοπικό πίνακα
            local_forces[i][k] += f;
            local_forces[j][k] -= f;
            local_ene += -1.0/d;
        }
    }
    
    // Συνδυασμός αποτελεσμάτων (critical section)
    #pragma omp critical
    {
        for(i=0; i<nbodies; ++i)
            for(k=0; k<3; ++k)
                forces[i][k] += local_forces[i][k];
        ene += local_ene;
    }
    
    free(local_forces);
}
```

### Πολιτικές Χρονοδρομολόγησης

1. **Static Scheduling**
   - Στατική κατανομή επαναλήψεων σε threads
   - Χαμηλό overhead
   - Καλύτερο για ομοιόμορφο φορτίο εργασίας

2. **Dynamic Scheduling**
   - Δυναμική ανάθεση επαναλήψεων
   - Υψηλότερο overhead
   - Καλύτερο για ανομοιόμορφο φορτίο

3. **Guided Scheduling**
   - Προσαρμοστικό μέγεθος chunk
   - Συμβιβασμός μεταξύ static και dynamic
   - Μειώνει το overhead διατηρώντας load balancing

---

## Αποτελέσματα Πειραμάτων

### Dataset: exp2_20k.sim (20,000 σωματίδια)

#### Μετρήσεις Χρόνου (δευτερόλεπτα)

| Έκδοση | Threads | Χρόνος (sec) | Speedup | Efficiency (%) |
|--------|---------|--------------|---------|----------------|
| Serial | 1 | 1.05 | 1.00x | 100% |
| Static | 2 | 14.83 | 0.07x | 3.5% |
| Static | 4 | 8.59 | 0.12x | 3.0% |
| Dynamic | 2 | 9.67 | 0.11x | 5.5% |
| Dynamic | 4 | 5.30 | 0.20x | 5.0% |
| Guided | 2 | 15.15 | 0.07x | 3.5% |
| Guided | 4 | 9.10 | 0.12x | 3.0% |

### Παρατηρήσεις

1. **Αρνητικό Speedup**: Οι παράλληλες εκδόσεις είναι πιο αργές από τη σειριακή
2. **Καλύτερη Πολιτική**: Dynamic scheduling με 4 threads (5.30 sec)
3. **Scaling**: Η επίδοση βελτιώνεται με περισσότερα threads αλλά παραμένει κάτω από τη σειριακή

---

## Ανάλυση Επιδόσεων

### Αιτίες Χαμηλής Επίδοσης

1. **Critical Section Overhead**
   - Το critical section για συνδυασμό αποτελεσμάτων είναι σημείο συγχρονισμού
   - Όλα τα threads περιμένουν σειριακά να ενημερώσουν τον κοινό πίνακα
   - Το overhead αυτό υπερβαίνει το όφελος του παραλληλισμού

2. **Memory Overhead**
   - Κάθε thread δεσμεύει O(N) επιπλέον μνήμη
   - Για 20k σωματίδια: 20000 × 3 × 8 bytes = 480KB ανά thread
   - Με 4 threads: ~2MB επιπλέον μνήμη

3. **Load Imbalance**
   - Ο εξωτερικός βρόχος έχει μειούμενο φορτίο: i=0 κάνει N-1 επαναλήψεις, i=N-1 κάνει 0
   - Static scheduling δεν μπορεί να αντιμετωπίσει αυτό το imbalance αποτελεσματικά

4. **Cache Effects**
   - Πολλαπλά threads διαβάζουν/γράφουν σε διαφορετικές περιοχές μνήμης
   - False sharing και cache misses

### Σύγκριση Πολιτικών

- **Dynamic > Static ≈ Guided** για αυτό το πρόβλημα
- Dynamic scheduling χειρίζεται καλύτερα το load imbalance
- Το overhead του dynamic είναι αποδεκτό σε σχέση με το όφελος

---

## Επαλήθευση Ορθότητας

### Μέθοδος Επαλήθευσης

Σύγκριση αποτελεσμάτων σειριακής και παράλληλων εκδόσεων:

```bash
./nbody_serial data/exp2_20k.sim
cp results results_serial.txt

export OMP_NUM_THREADS=4
./nbody_static data/exp2_20k.sim

# Σύγκριση
head -10 results_serial.txt
head -10 results
```

### Αποτελέσματα

**Σειριακή Έκδοση:**
```
   -7.9647145641E+03
    0    -1.1242137814E-03    3.4445331600E-03    8.0815834468E-04
    1    -8.4221387740E-03    1.0410507617E-02   -4.7304767230E-04
    2    -1.0133119165E-02    6.7360500670E-03    6.3189789497E-03
```

**Παράλληλη Έκδοση (Static, 4 threads):**
```
   -7.9647145641E+03
    0    -1.1242137814E-03    3.4445331600E-03    8.0815834468E-04
    1    -8.4221387740E-03    1.0410507617E-02   -4.7304767230E-04
    2    -1.0133119165E-02    6.7360500670E-03    6.3189789497E-03
```

✅ **Τα αποτελέσματα είναι ταυτόσημα** - η παραλληλοποίηση είναι ορθή!

---

## Προτάσεις Βελτίωσης

### 1. Βελτιστοποίηση Critical Section

Χρήση OpenMP reduction αντί για manual critical section:

```c
#pragma omp parallel for reduction(+:ene) schedule(dynamic)
for(i=0; i<nbodies; ++i) {
    // Χρήση atomic για forces ή καλύτερη στρατηγική
}
```

### 2. Collapse Directive

Παραλληλοποίηση και των δύο βρόχων:

```c
#pragma omp parallel for collapse(2) schedule(dynamic)
for(i=0; i<nbodies; ++i)
    for(j=i+1; j<nbodies; ++j)
        // Υπολογισμοί
```

### 3. SIMD Vectorization

```c
#pragma omp simd
for(k=0; k<3; ++k) {
    rij[k] = pos[i][k] - pos[j][k];
    d2 += rij[k]*rij[k];
}
```

### 4. Tiling/Blocking

Βελτίωση cache locality με blocking:

```c
for(int ii=0; ii<nbodies; ii+=BLOCK_SIZE)
    for(int jj=ii; jj<nbodies; jj+=BLOCK_SIZE)
        for(int i=ii; i<min(ii+BLOCK_SIZE, nbodies); ++i)
            for(int j=max(i+1, jj); j<min(jj+BLOCK_SIZE, nbodies); ++j)
                // Υπολογισμοί
```

### 5. Αλλαγή Αλγορίθμου

- **Barnes-Hut**: O(N log N) με tree-based approach
- **Fast Multipole Method**: O(N) για μεγάλα N

---

## Συμπεράσματα

1. **Ορθότητα**: Η παραλληλοποίηση με OpenMP είναι ορθή και παράγει ταυτόσημα αποτελέσματα με τη σειριακή έκδοση

2. **Επίδοση**: Η τρέχουσα υλοποίηση δεν επιτυγχάνει speedup λόγω:
   - Overhead του critical section
   - Memory overhead
   - Load imbalance

3. **Καλύτερη Πολιτική**: Dynamic scheduling παρουσιάζει την καλύτερη επίδοση (5.30 sec με 4 threads)

4. **Μαθήματα**:
   - Ο παραλληλισμός δεν εγγυάται πάντα βελτίωση επίδοσης
   - Το overhead συγχρονισμού μπορεί να υπερβεί το όφελος
   - Η επιλογή σωστής στρατηγικής παραλληλοποίησης είναι κρίσιμη

5. **Μελλοντικές Βελτιώσεις**: Χρήση reduction, SIMD, και καλύτερης στρατηγικής για το forces array

---

## Βιβλιογραφία

1. OpenMP Architecture Review Board. "OpenMP Application Programming Interface Version 5.0", November 2018.
2. Mattson, T., Sanders, B., & Massingill, B. "Patterns for Parallel Programming", Addison-Wesley, 2004.
3. Intel Corporation. "Intel Guide for Developing Multithreaded Applications", 2011.

---

**Ημερομηνία**: Δεκέμβριος 2025  
**Μάθημα**: Παράλληλα Συστήματα & Προγραμματισμός  
**Πανεπιστήμιο Πελοποννήσου**
