#!/bin/bash

echo "Quick Performance Test"
echo "======================"
echo ""

# Test with smaller dataset
DATASET="data/exp2_20k.sim"

echo "Serial version:"
./nbody_serial $DATASET 2>&1 | grep "Calculation time"
cp results results_serial.txt

echo ""
echo "Parallel versions with 2 threads:"
export OMP_NUM_THREADS=2

echo "  Static:"
./nbody_static $DATASET 2>&1 | grep "Calculation time"

echo "  Dynamic:"
./nbody_dynamic $DATASET 2>&1 | grep "Calculation time"

echo "  Guided:"
./nbody_guided $DATASET 2>&1 | grep "Calculation time"

echo ""
echo "Parallel versions with 4 threads:"
export OMP_NUM_THREADS=4

echo "  Static:"
./nbody_static $DATASET 2>&1 | grep "Calculation time"

echo "  Dynamic:"
./nbody_dynamic $DATASET 2>&1 | grep "Calculation time"

echo "  Guided:"
./nbody_guided $DATASET 2>&1 | grep "Calculation time"

echo ""
echo "Verifying correctness (comparing first 10 lines):"
diff <(head -10 results_serial.txt) <(head -10 results) && echo "Results match!" || echo "Results differ!"
