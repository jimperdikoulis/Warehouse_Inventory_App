# Εξήγηση Κώδικα N-Body Simulation

## Τι Κάνει ο Κώδικας;

Ο κώδικας προσομοιώνει την **βαρυτική αλληλεπίδραση** μεταξύ N σωμάτων (π.χ. πλανήτες, αστέρια).

### Βασικά Βήματα:

1. **Διάβασμα Δεδομένων**: Φορτώνει τις θέσεις των σωμάτων από αρχείο
2. **Υπολογισμός Δυνάμεων**: Για κάθε ζεύγος σωμάτων (i,j):
   - Υπολογίζει την απόσταση: `d = sqrt((xi-xj)² + (yi-yj)² + (zi-zj)²)`
   - Υπολογίζει τη δύναμη: `F = rij / d³` (νόμος του Newton)
   - Ενημερώνει τις δυνάμεις και στα δύο σώματα
3. **Αποθήκευση Αποτελεσμάτων**: Γράφει τις δυνάμεις σε αρχείο

---

## Παραλληλοποίηση με OpenMP

### Οι Κρίσιμες Εντολές:

#### 1. **`#pragma omp parallel for`**
```c
#pragma omp parallel for private(j, k, rij, d, d2, d3) reduction(+:ene) schedule(runtime)
for(i=0; i<nbodies-1; i++) {
    // Κώδικας που εκτελείται παράλληλα
}
```

**Τι κάνει:**
- Δημιουργεί πολλά threads (νήματα εκτέλεσης)
- Μοιράζει τις επαναλήψεις του βρόχου στα threads
- Κάθε thread υπολογίζει δυνάμεις για διαφορετικά σώματα

**Παράμετροι:**
- `private(...)`: Κάθε thread έχει το δικό του αντίγραφο αυτών των μεταβλητών
- `reduction(+:ene)`: Συγκεντρώνει το άθροισμα της ενέργειας από όλα τα threads
- `schedule(runtime)`: Η πολιτική χρονοδρομολόγησης ορίζεται κατά την εκτέλεση

#### 2. **`#pragma omp atomic`**
```c
#pragma omp atomic
forces[j][k] -= f;
```

**Τι κάνει:**
- Εξασφαλίζει ότι η ενημέρωση γίνεται **ατομικά** (atomically)
- Αποτρέπει race conditions όταν πολλά threads προσπαθούν να ενημερώσουν το ίδιο `forces[j]`

**Γιατί χρειάζεται:**
- Το `forces[i]` είναι ασφαλές (κάθε thread έχει διαφορετικό i)
- Το `forces[j]` ΔΕΝ είναι ασφαλές (το j μπορεί να είναι κοινό σε πολλά threads)

---

## Scheduling Policies

### 1. **Static Scheduling**
```bash
export OMP_SCHEDULE="static"
```
- Μοιράζει τις επαναλήψεις **εξ αρχής** σε ίσα κομμάτια
- Κάθε thread παίρνει ένα συνεχόμενο μπλοκ επαναλήψεων
- **Πλεονέκτημα**: Χαμηλό overhead
- **Μειονέκτημα**: Ανισορροπία φορτίου αν οι επαναλήψεις έχουν διαφορετικό κόστος

### 2. **Dynamic Scheduling**
```bash
export OMP_SCHEDULE="dynamic"
```
- Μοιράζει τις επαναλήψεις **δυναμικά** κατά την εκτέλεση
- Κάθε thread παίρνει μια επανάληψη όταν τελειώσει την προηγούμενη
- **Πλεονέκτημα**: Καλύτερη ισορροπία φορτίου
- **Μειονέκτημα**: Μεγαλύτερο overhead

### 3. **Guided Scheduling**
```bash
export OMP_SCHEDULE="guided"
```
- Συνδυασμός static και dynamic
- Αρχικά δίνει μεγάλα μπλοκ, μετά μικρότερα
- **Πλεονέκτημα**: Καλή ισορροπία με μέτριο overhead

---

## Μεταβλητές Περιβάλλοντος

### **OMP_NUM_THREADS**
```bash
export OMP_NUM_THREADS=4
```
Ορίζει πόσα threads θα χρησιμοποιηθούν (π.χ. 2, 4, 8)

### **OMP_SCHEDULE**
```bash
export OMP_SCHEDULE="static"
export OMP_SCHEDULE="dynamic"
export OMP_SCHEDULE="guided"
```
Ορίζει την πολιτική χρονοδρομολόγησης

---

## Παράδειγμα Εκτέλεσης

```bash
# Compile
gcc -O3 -fopenmp nbody_parallel.c -o nbody_parallel -lm

# Run with 4 threads, static scheduling
export OMP_NUM_THREADS=4
export OMP_SCHEDULE="static"
./nbody_parallel exp1_55k.sim

# Run with 2 threads, dynamic scheduling
export OMP_NUM_THREADS=2
export OMP_SCHEDULE="dynamic"
./nbody_parallel exp2_20k.sim
```

---

## Μέτρηση Απόδοσης

### **Speedup**
```
Speedup = T_serial / T_parallel
```
- Πόσο πιο γρήγορο είναι το παράλληλο πρόγραμμα
- Ιδανικό: Speedup = Αριθμός threads (π.χ. 4x με 4 threads)

### **Efficiency**
```
Efficiency = Speedup / Num_Threads
```
- Πόσο καλά χρησιμοποιούνται οι πόροι
- Ιδανικό: 100% (1.0)

---

## Προβλήματα Παραλληλοποίησης

### 1. **Race Conditions**
- Πολλά threads ενημερώνουν την ίδια μεταβλητή ταυτόχρονα
- **Λύση**: `#pragma omp atomic` ή `#pragma omp critical`

### 2. **False Sharing**
- Threads ενημερώνουν διαφορετικά δεδομένα που βρίσκονται στην ίδια cache line
- **Λύση**: Padding ή αναδιοργάνωση δεδομένων

### 3. **Load Imbalance**
- Κάποια threads τελειώνουν νωρίτερα και περιμένουν
- **Λύση**: Dynamic ή guided scheduling

### 4. **Overhead**
- Το κόστος δημιουργίας threads και συγχρονισμού
- **Λύση**: Μεγαλύτερα προβλήματα, λιγότερος συγχρονισμός

---

## Σύνοψη

Ο κώδικας παραλληλοποιεί έναν **O(N²) αλγόριθμο** χρησιμοποιώντας:
- **OpenMP directives** για εύκολη παραλληλοποίηση
- **Atomic operations** για ασφάλεια
- **Runtime scheduling** για ευελιξία
- **Reduction** για συγκέντρωση αποτελεσμάτων

Το αποτέλεσμα είναι ένα πρόγραμμα που μπορεί να εκτελεστεί **πολλές φορές πιο γρήγορα** σε πολυπύρηνα συστήματα!
