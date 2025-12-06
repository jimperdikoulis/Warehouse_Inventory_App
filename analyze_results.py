#!/usr/bin/env python3
"""
Ανάλυση αποτελεσμάτων benchmarks και δημιουργία αναφοράς
"""

import csv
from collections import defaultdict
from statistics import mean, stdev

def read_results(filename):
    """Διάβασμα αποτελεσμάτων από CSV"""
    results = defaultdict(lambda: defaultdict(list))
    
    with open(filename, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            input_file = row['input_file']
            threads = row['threads']
            schedule = row['schedule']
            time_sec = float(row['time_sec'])
            
            key = f"{threads}_{schedule}"
            results[input_file][key].append(time_sec)
    
    return results

def calculate_stats(times):
    """Υπολογισμός στατιστικών"""
    avg = mean(times)
    std = stdev(times) if len(times) > 1 else 0.0
    return avg, std

def generate_report(results):
    """Δημιουργία αναφοράς"""
    print("=" * 80)
    print("ΑΝΑΦΟΡΑ ΑΠΟΤΕΛΕΣΜΑΤΩΝ - N-BODY PARALLEL SIMULATION")
    print("=" * 80)
    print()
    
    for input_file in sorted(results.keys()):
        print(f"\n{'=' * 80}")
        print(f"Input File: {input_file}")
        print(f"{'=' * 80}\n")
        
        # Βρες το serial baseline
        serial_key = "1_serial"
        if serial_key in results[input_file]:
            serial_times = results[input_file][serial_key]
            serial_avg, serial_std = calculate_stats(serial_times)
            
            print(f"Serial Baseline:")
            print(f"  Average Time: {serial_avg:.4f} sec")
            print(f"  Std Dev:      {serial_std:.4f} sec")
            print()
        else:
            serial_avg = None
        
        # Εμφάνιση αποτελεσμάτων για κάθε παράλληλη διαμόρφωση
        print(f"{'Threads':<10} {'Schedule':<12} {'Avg Time (s)':<15} {'Std Dev':<12} {'Speedup':<10} {'Efficiency':<12}")
        print("-" * 80)
        
        for key in sorted(results[input_file].keys()):
            if key == serial_key:
                continue
                
            threads, schedule = key.split('_', 1)
            times = results[input_file][key]
            avg, std = calculate_stats(times)
            
            if serial_avg:
                speedup = serial_avg / avg
                efficiency = (speedup / int(threads)) * 100
                print(f"{threads:<10} {schedule:<12} {avg:<15.4f} {std:<12.4f} {speedup:<10.2f} {efficiency:<12.1f}%")
            else:
                print(f"{threads:<10} {schedule:<12} {avg:<15.4f} {std:<12.4f} {'N/A':<10} {'N/A':<12}")
        
        print()
    
    print("=" * 80)
    print("\nΣημειώσεις:")
    print("- Speedup = Serial Time / Parallel Time")
    print("- Efficiency = (Speedup / Threads) × 100%")
    print("- Κάθε μέτρηση είναι ο μέσος όρος 5 εκτελέσεων")
    print("=" * 80)

if __name__ == "__main__":
    import sys
    
    results_file = "benchmark_results/results.csv"
    
    try:
        results = read_results(results_file)
        generate_report(results)
    except FileNotFoundError:
        print(f"Error: Το αρχείο {results_file} δεν βρέθηκε!")
        print("Εκτελέστε πρώτα το ./run_benchmarks.sh")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
