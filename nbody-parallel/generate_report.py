#!/usr/bin/env python3
"""
Generate performance analysis report for N-body simulation experiments
"""

import os
import glob
import re
from collections import defaultdict

RESULTS_DIR = "results"

def read_avg_time(filename):
    """Read average time from file"""
    try:
        with open(filename, 'r') as f:
            return float(f.read().strip())
    except:
        return None

def parse_filename(filename):
    """Parse result filename to extract configuration"""
    basename = os.path.basename(filename)
    
    # Pattern: {scheduling}_{threads}t_{dataset}_avg.txt
    # or serial_{dataset}_avg.txt
    
    if basename.startswith('serial_'):
        match = re.match(r'serial_(\w+)_avg\.txt', basename)
        if match:
            return {
                'type': 'serial',
                'dataset': match.group(1),
                'threads': 1,
                'scheduling': 'N/A'
            }
    else:
        match = re.match(r'(\w+)_(\d+)t_(\w+)_avg\.txt', basename)
        if match:
            return {
                'type': 'parallel',
                'scheduling': match.group(1),
                'threads': int(match.group(2)),
                'dataset': match.group(3)
            }
    
    return None

def calculate_speedup(serial_time, parallel_time):
    """Calculate speedup"""
    if parallel_time and parallel_time > 0:
        return serial_time / parallel_time
    return 0

def calculate_efficiency(speedup, threads):
    """Calculate parallel efficiency"""
    if threads > 0:
        return (speedup / threads) * 100
    return 0

def main():
    print("\n" + "="*80)
    print("N-BODY SIMULATION - PERFORMANCE ANALYSIS REPORT")
    print("="*80 + "\n")
    
    # Find all average time files
    avg_files = glob.glob(os.path.join(RESULTS_DIR, "*_avg.txt"))
    
    if not avg_files:
        print("No results found!")
        return
    
    # Organize results by dataset
    results = defaultdict(lambda: defaultdict(dict))
    serial_times = {}
    
    for filename in avg_files:
        config = parse_filename(filename)
        if not config:
            continue
        
        time = read_avg_time(filename)
        if time is None:
            continue
        
        dataset = config['dataset']
        
        if config['type'] == 'serial':
            serial_times[dataset] = time
            results[dataset]['serial'] = {'time': time}
        else:
            scheduling = config['scheduling']
            threads = config['threads']
            
            if scheduling not in results[dataset]:
                results[dataset][scheduling] = {}
            
            results[dataset][scheduling][threads] = {'time': time}
    
    # Generate report for each dataset
    for dataset in sorted(results.keys()):
        print(f"\nDataset: {dataset}")
        print("-" * 80)
        
        serial_time = serial_times.get(dataset)
        if not serial_time:
            print("  No serial baseline found!")
            continue
        
        print(f"\n  Serial Execution Time: {serial_time:.4f} seconds")
        print()
        
        # Table header
        print(f"  {'Scheduling':<12} {'Threads':<8} {'Time (s)':<12} {'Speedup':<10} {'Efficiency (%)':<15}")
        print(f"  {'-'*12} {'-'*8} {'-'*12} {'-'*10} {'-'*15}")
        
        # Print results for each scheduling policy
        for scheduling in ['static', 'dynamic', 'guided']:
            if scheduling not in results[dataset]:
                continue
            
            for threads in sorted(results[dataset][scheduling].keys()):
                data = results[dataset][scheduling][threads]
                time = data['time']
                speedup = calculate_speedup(serial_time, time)
                efficiency = calculate_efficiency(speedup, threads)
                
                print(f"  {scheduling:<12} {threads:<8} {time:<12.4f} {speedup:<10.2f} {efficiency:<15.2f}")
        
        print()
        
        # Find best configuration
        best_speedup = 0
        best_config = None
        
        for scheduling in ['static', 'dynamic', 'guided']:
            if scheduling not in results[dataset]:
                continue
            
            for threads in results[dataset][scheduling].keys():
                time = results[dataset][scheduling][threads]['time']
                speedup = calculate_speedup(serial_time, time)
                
                if speedup > best_speedup:
                    best_speedup = speedup
                    best_config = (scheduling, threads, time)
        
        if best_config:
            scheduling, threads, time = best_config
            efficiency = calculate_efficiency(best_speedup, threads)
            print(f"  Best Configuration:")
            print(f"    Scheduling: {scheduling}")
            print(f"    Threads: {threads}")
            print(f"    Time: {time:.4f} seconds")
            print(f"    Speedup: {best_speedup:.2f}x")
            print(f"    Efficiency: {efficiency:.2f}%")
        
        print()
    
    print("="*80)
    print("\nNotes:")
    print("  - Speedup = Serial Time / Parallel Time")
    print("  - Efficiency = (Speedup / Number of Threads) × 100%")
    print("  - Higher speedup and efficiency indicate better parallelization")
    print()
    
    # Save report to file
    report_file = os.path.join(RESULTS_DIR, "performance_report.txt")
    print(f"Report saved to: {report_file}")
    
    # Redirect output to file
    import sys
    original_stdout = sys.stdout
    with open(report_file, 'w') as f:
        sys.stdout = f
        main_report()
    sys.stdout = original_stdout

def main_report():
    """Generate report content for file"""
    print("="*80)
    print("N-BODY SIMULATION - PERFORMANCE ANALYSIS REPORT")
    print("="*80 + "\n")
    
    avg_files = glob.glob(os.path.join(RESULTS_DIR, "*_avg.txt"))
    results = defaultdict(lambda: defaultdict(dict))
    serial_times = {}
    
    for filename in avg_files:
        config = parse_filename(filename)
        if not config:
            continue
        
        time = read_avg_time(filename)
        if time is None:
            continue
        
        dataset = config['dataset']
        
        if config['type'] == 'serial':
            serial_times[dataset] = time
            results[dataset]['serial'] = {'time': time}
        else:
            scheduling = config['scheduling']
            threads = config['threads']
            
            if scheduling not in results[dataset]:
                results[dataset][scheduling] = {}
            
            results[dataset][scheduling][threads] = {'time': time}
    
    for dataset in sorted(results.keys()):
        print(f"\nDataset: {dataset}")
        print("-" * 80)
        
        serial_time = serial_times.get(dataset)
        if not serial_time:
            continue
        
        print(f"\nSerial Execution Time: {serial_time:.4f} seconds\n")
        print(f"{'Scheduling':<12} {'Threads':<8} {'Time (s)':<12} {'Speedup':<10} {'Efficiency (%)':<15}")
        print(f"{'-'*12} {'-'*8} {'-'*12} {'-'*10} {'-'*15}")
        
        for scheduling in ['static', 'dynamic', 'guided']:
            if scheduling not in results[dataset]:
                continue
            
            for threads in sorted(results[dataset][scheduling].keys()):
                data = results[dataset][scheduling][threads]
                time = data['time']
                speedup = calculate_speedup(serial_time, time)
                efficiency = calculate_efficiency(speedup, threads)
                
                print(f"{scheduling:<12} {threads:<8} {time:<12.4f} {speedup:<10.2f} {efficiency:<15.2f}")

if __name__ == "__main__":
    main()
