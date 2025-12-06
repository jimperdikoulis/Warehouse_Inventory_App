#!/bin/bash
# Script για εκτέλεση benchmarks με διαφορετικές παραμέτρους

# Ορισμός παραμέτρων
INPUT_FILES=("exp2_20k.sim" "exp1_55k.sim")
THREAD_COUNTS=(1 2 4)
SCHEDULES=("static" "dynamic" "guided")
RUNS=5

# Δημιουργία φακέλου αποτελεσμάτων
mkdir -p benchmark_results
RESULTS_FILE="benchmark_results/results.csv"

echo "Starting benchmarks..."
echo "Configuration: ${RUNS} runs per configuration"
echo ""

# Αρχικοποίηση CSV
echo "input_file,threads,schedule,run,time_sec" > $RESULTS_FILE

# Εκτέλεση serial version για baseline
echo "=== Running Serial Version ==="
for input_file in "${INPUT_FILES[@]}"; do
    echo "  Input: $input_file"
    for run in $(seq 1 $RUNS); do
        echo -n "    Run $run/$RUNS... "
        time_output=$(./nbody_serial $input_file 2>&1 | grep "Calculation time" | awk '{print $3}')
        echo "$input_file,1,serial,$run,$time_output" >> $RESULTS_FILE
        echo "${time_output}s"
    done
done

echo ""
echo "=== Running Parallel Versions ==="

# Εκτέλεση parallel versions
for input_file in "${INPUT_FILES[@]}"; do
    echo "Input: $input_file"
    
    for threads in "${THREAD_COUNTS[@]}"; do
        if [ $threads -eq 1 ]; then
            continue  # Skip threads=1 for parallel (already done in serial)
        fi
        
        for schedule in "${SCHEDULES[@]}"; do
            echo "  Threads: $threads, Schedule: $schedule"
            
            export OMP_NUM_THREADS=$threads
            export OMP_SCHEDULE="$schedule"
            
            for run in $(seq 1 $RUNS); do
                echo -n "    Run $run/$RUNS... "
                time_output=$(./nbody_parallel $input_file 2>&1 | grep "Calculation time" | awk '{print $3}')
                echo "$input_file,$threads,$schedule,$run,$time_output" >> $RESULTS_FILE
                echo "${time_output}s"
            done
        done
    done
    echo ""
done

echo "✓ Benchmarks complete!"
echo "Results saved to: $RESULTS_FILE"
echo ""
echo "Run './analyze_results.py' to generate performance report"
