# Οι Εντολές που Κρύβονται Πίσω από την Άσκηση

## 1. Compilation (Μεταγλώττιση)

### Serial Version
```bash
gcc -O3 nbody_serial.c -o nbody_serial -lm
```

**Εξήγηση:**
- `gcc`: Ο μεταγλωττιστής C
- `-O3`: Μέγιστη βελτιστοποίηση (optimization level 3)
- `nbody_serial.c`: Το αρχείο πηγαίου κώδικα
- `-o nbody_serial`: Όνομα του εκτελέσιμου αρχείου
- `-lm`: Link με τη μαθηματική βιβλιοθήκη (για sqrt, pow, κλπ)

### Parallel Version
```bash
gcc -O3 -fopenmp nbody_parallel.c -o nbody_parallel -lm
```

**Εξήγηση:**
- `-fopenmp`: Ενεργοποιεί την υποστήριξη OpenMP
- Όλα τα υπόλοιπα ίδια με το serial

---

## 2. Execution (Εκτέλεση)

### Serial Execution
```bash
./nbody_serial exp1_55k.sim
```

**Τι κάνει:**
- Εκτελεί το serial πρόγραμμα
- Διαβάζει το αρχείο `exp1_55k.sim` (55,000 σώματα)
- Υπολογίζει δυνάμεις σειριακά (ένα-ένα)
- Αποθηκεύει αποτελέσματα στο `results`

### Parallel Execution με 2 Threads
```bash
export OMP_NUM_THREADS=2
export OMP_SCHEDULE="static"
./nbody_parallel exp1_55k.sim
```

**Τι κάνει:**
- `export OMP_NUM_THREADS=2`: Ορίζει 2 threads
- `export OMP_SCHEDULE="static"`: Χρήση static scheduling
- Εκτελεί το παράλληλο πρόγραμμα με 2 threads

### Parallel Execution με 4 Threads και Dynamic Scheduling
```bash
export OMP_NUM_THREADS=4
export OMP_SCHEDULE="dynamic"
./nbody_parallel exp2_20k.sim
```

**Τι κάνει:**
- Χρησιμοποιεί 4 threads
- Dynamic scheduling για καλύτερη ισορροπία φορτίου
- Επεξεργάζεται το μικρότερο dataset (20,000 σώματα)

---

## 3. Benchmarking (Μέτρηση Απόδοσης)

### Εκτέλεση 5 Φορές και Υπολογισμός Μέσου Όρου
```bash
#!/bin/bash
RUNS=5
total_time=0

for run in $(seq 1 $RUNS); do
    # Εκτέλεση και εξαγωγή χρόνου
    time_output=$(./nbody_parallel exp1_55k.sim 2>&1 | grep "Calculation time")
    time_value=$(echo $time_output | awk '{print $3}')
    total_time=$(echo "$total_time + $time_value" | bc)
done

# Υπολογισμός μέσου όρου
avg_time=$(echo "scale=6; $total_time / $RUNS" | bc)
echo "Average time: $avg_time seconds"
```

**Τι κάνει:**
- Εκτελεί το πρόγραμμα 5 φορές
- Εξάγει τον χρόνο από κάθε εκτέλεση
- Υπολογίζει τον μέσο όρο

---

## 4. Σύγκριση Αποτελεσμάτων

### Έλεγχος Ορθότητας
```bash
# Εκτέλεση serial
./nbody_serial exp1_55k.sim
mv results results_serial

# Εκτέλεση parallel
export OMP_NUM_THREADS=4
export OMP_SCHEDULE="static"
./nbody_parallel exp1_55k.sim
mv results results_parallel

# Σύγκριση
diff results_serial results_parallel
```

**Τι κάνει:**
- Εκτελεί και τις δύο εκδόσεις
- Συγκρίνει τα αποτελέσματα
- Αν είναι ίδια → Σωστή παραλληλοποίηση!

---

## 5. Πλήρες Benchmark Script

```bash
#!/bin/bash

# Datasets
DATASETS=("exp2_20k.sim" "exp1_55k.sim")

# Thread counts
THREADS=(1 2 4)

# Scheduling policies
SCHEDULES=("static" "dynamic" "guided")

# Number of runs per configuration
RUNS=5

# Results file
RESULTS="benchmark_results.csv"
echo "Dataset,Threads,Schedule,Run,Time" > $RESULTS

# Run experiments
for dataset in "${DATASETS[@]}"; do
    for threads in "${THREADS[@]}"; do
        for schedule in "${SCHEDULES[@]}"; do
            export OMP_NUM_THREADS=$threads
            export OMP_SCHEDULE="$schedule"
            
            for run in $(seq 1 $RUNS); do
                echo "Running: $dataset, $threads threads, $schedule, run $run"
                
                # Execute and extract time
                output=$(./nbody_parallel $dataset 2>&1)
                time=$(echo "$output" | grep "Calculation time" | awk '{print $3}')
                
                # Save to CSV
                echo "$dataset,$threads,$schedule,$run,$time" >> $RESULTS
            done
        done
    done
done

echo "Benchmark complete! Results saved to $RESULTS"
```

**Τι κάνει:**
- Εκτελεί **όλους** τους συνδυασμούς:
  - 2 datasets × 3 thread counts × 3 schedules × 5 runs = **90 εκτελέσεις**
- Αποθηκεύει όλα τα αποτελέσματα σε CSV

---

## 6. Ανάλυση Αποτελεσμάτων

### Υπολογισμός Speedup
```python
#!/usr/bin/env python3
import csv

# Read results
results = {}
with open('benchmark_results.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        key = (row['Dataset'], row['Threads'], row['Schedule'])
        if key not in results:
            results[key] = []
        results[key].append(float(row['Time']))

# Calculate averages and speedup
for key, times in results.items():
    dataset, threads, schedule = key
    avg_time = sum(times) / len(times)
    
    # Get serial time (1 thread)
    serial_key = (dataset, '1', schedule)
    if serial_key in results:
        serial_time = sum(results[serial_key]) / len(results[serial_key])
        speedup = serial_time / avg_time
        efficiency = speedup / int(threads)
        
        print(f"{dataset}, {threads} threads, {schedule}:")
        print(f"  Avg Time: {avg_time:.4f}s")
        print(f"  Speedup: {speedup:.2f}x")
        print(f"  Efficiency: {efficiency:.2%}")
```

**Τι κάνει:**
- Διαβάζει το CSV με τα αποτελέσματα
- Υπολογίζει μέσους όρους
- Υπολογίζει speedup και efficiency

---

## 7. Debugging και Profiling

### Έλεγχος για Race Conditions
```bash
# Compile με sanitizers
gcc -O3 -fopenmp -fsanitize=thread nbody_parallel.c -o nbody_debug -lm

# Run
./nbody_debug exp2_20k.sim
```

### Profiling με gprof
```bash
# Compile με profiling
gcc -O3 -fopenmp -pg nbody_parallel.c -o nbody_profile -lm

# Run
./nbody_profile exp1_55k.sim

# Analyze
gprof nbody_profile gmon.out > analysis.txt
```

---

## 8. Χρήσιμες Εντολές Συστήματος

### Έλεγχος Διαθέσιμων Πυρήνων
```bash
# Linux
nproc
lscpu

# macOS
sysctl -n hw.ncpu
```

### Παρακολούθηση CPU Usage
```bash
# Κατά την εκτέλεση
top -p $(pgrep nbody_parallel)

# Ή
htop
```

### Μέτρηση Memory Usage
```bash
/usr/bin/time -v ./nbody_parallel exp1_55k.sim
```

---

## Σύνοψη Βασικών Εντολών

| Εντολή | Σκοπός |
|--------|--------|
| `gcc -O3 -fopenmp` | Μεταγλώττιση με OpenMP |
| `export OMP_NUM_THREADS=N` | Ορισμός αριθμού threads |
| `export OMP_SCHEDULE="policy"` | Ορισμός scheduling policy |
| `./program input.sim` | Εκτέλεση προγράμματος |
| `time ./program` | Μέτρηση χρόνου εκτέλεσης |
| `diff file1 file2` | Σύγκριση αποτελεσμάτων |

---

## Τι Μαθαίνουμε;

1. **Compilation**: Πώς να μεταγλωττίσουμε παράλληλο κώδικα
2. **Execution**: Πώς να ελέγξουμε threads και scheduling
3. **Benchmarking**: Πώς να μετρήσουμε απόδοση
4. **Analysis**: Πώς να υπολογίσουμε speedup και efficiency
5. **Debugging**: Πώς να βρούμε προβλήματα παραλληλισμού

Όλες αυτές οι εντολές **κρύβονται πίσω** από την άσκηση και είναι απαραίτητες για την ολοκλήρωσή της!
