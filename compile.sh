#!/bin/bash
# Script για compilation των serial και parallel εκδόσεων

echo "Compiling serial version..."
gcc -O3 nbody_serial.c -o nbody_serial -lm

echo "Compiling parallel version..."
gcc -O3 -fopenmp nbody_parallel.c -o nbody_parallel -lm

echo ""
echo "✓ Compilation complete!"
echo "  Serial executable: ./nbody_serial"
echo "  Parallel executable: ./nbody_parallel"
