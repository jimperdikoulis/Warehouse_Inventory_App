#!/bin/bash

# Script to run N-body experiments with different configurations
# Runs each configuration 5 times and calculates averages

RESULTS_DIR="results"
DATA_DIR="data"
ITERATIONS=5

# Test datasets
DATASETS=("exp2_20k.sim" "exp1_55k.sim")

# Thread counts to test
THREAD_COUNTS=(1 2 4 8)

# Scheduling policies
SCHEDULINGS=("static" "dynamic" "guided")

# Create results directory
mkdir -p $RESULTS_DIR

# Function to extract calculation time from output
extract_time() {
    grep "Calculation time" | awk '{print $3}'
}

# Function to calculate average
calculate_average() {
    awk '{sum+=$1} END {print sum/NR}'
}

echo "=========================================="
echo "N-Body Simulation Performance Experiments"
echo "=========================================="
echo ""

# Get system information
echo "System Information:"
echo "-------------------"
lscpu | grep "Model name" || echo "CPU: Information not available"
lscpu | grep "^CPU(s):" || echo "Cores: Information not available"
lscpu | grep "CPU MHz" || echo "Frequency: Information not available"
free -h | grep "Mem:" || echo "Memory: Information not available"
echo ""

# Run serial version first
echo "Running Serial Version..."
echo "========================="
for dataset in "${DATASETS[@]}"; do
    echo ""
    echo "Dataset: $dataset"
    times_file="$RESULTS_DIR/serial_${dataset%.sim}_times.txt"
    rm -f $times_file
    
    for i in $(seq 1 $ITERATIONS); do
        echo -n "  Run $i: "
        time_output=$(./nbody_serial $DATA_DIR/$dataset 2>&1 | extract_time)
        echo "$time_output sec"
        echo "$time_output" >> $times_file
    done
    
    avg_time=$(cat $times_file | calculate_average)
    echo "  Average: $avg_time sec"
    echo "$avg_time" > "$RESULTS_DIR/serial_${dataset%.sim}_avg.txt"
    
    # Save baseline results
    cp results "$RESULTS_DIR/serial_${dataset%.sim}_results.txt"
done

echo ""
echo "Running Parallel Versions..."
echo "============================="

# Run parallel versions
for scheduling in "${SCHEDULINGS[@]}"; do
    echo ""
    echo "Scheduling Policy: $scheduling"
    echo "-------------------"
    
    for threads in "${THREAD_COUNTS[@]}"; do
        export OMP_NUM_THREADS=$threads
        echo ""
        echo "  Threads: $threads"
        
        for dataset in "${DATASETS[@]}"; do
            echo "    Dataset: $dataset"
            times_file="$RESULTS_DIR/${scheduling}_${threads}t_${dataset%.sim}_times.txt"
            rm -f $times_file
            
            for i in $(seq 1 $ITERATIONS); do
                echo -n "      Run $i: "
                time_output=$(./nbody_${scheduling} $DATA_DIR/$dataset 2>&1 | extract_time)
                echo "$time_output sec"
                echo "$time_output" >> $times_file
            done
            
            avg_time=$(cat $times_file | calculate_average)
            echo "      Average: $avg_time sec"
            echo "$avg_time" > "$RESULTS_DIR/${scheduling}_${threads}t_${dataset%.sim}_avg.txt"
            
            # Save results for verification
            cp results "$RESULTS_DIR/${scheduling}_${threads}t_${dataset%.sim}_results.txt"
        done
    done
done

echo ""
echo "=========================================="
echo "Experiments Complete!"
echo "=========================================="
echo ""
echo "Results saved in: $RESULTS_DIR/"
echo ""

# Generate summary report
echo "Generating Summary Report..."
python3 generate_report.py

echo "Done!"
