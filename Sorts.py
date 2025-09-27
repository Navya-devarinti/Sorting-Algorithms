
import csv
import time
import os
import sys
import psutil
import tracemalloc
from typing import Optional
import subprocess

class Node:
    """Node for doubly linked list"""
    def __init__(self, data: dict):
        self.data = data
        self.prev: Optional[Node] = None
        self.next: Optional[Node] = None

class LinkedList:
    """Doubly Linked List implementation for memory database"""
    
    def __init__(self):
        self.head: Optional[Node] = None
        self.tail: Optional[Node] = None
        self.size = 0
    
    def append(self, data: dict):
        """Add node to the end of the list"""
        new_node = Node(data)
        if not self.head:
            self.head = new_node
            self.tail = new_node
        else:
            new_node.prev = self.tail
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1
    
    def bubble_sort(self, key: str):
        """Bubble sort implementation"""
        if not self.head or not self.head.next:
            return
        
        swapped = True
        while swapped:
            swapped = False
            current = self.head
            
            while current and current.next:
                if current.data[key] > current.next.data[key]:
                    # Swap data
                    current.data, current.next.data = current.next.data, current.data
                    swapped = True
                current = current.next
    
    def insertion_sort(self, key: str):
        """Insertion sort implementation"""
        if not self.head or not self.head.next:
            return
        
        sorted_list = None
        current = self.head
        
        while current:
            next_node = current.next
            sorted_list = self._sorted_insert(sorted_list, current, key)
            current = next_node
        
        self.head = sorted_list
        # Update tail
        self.tail = sorted_list
        while self.tail and self.tail.next:
            self.tail = self.tail.next
    
    def _sorted_insert(self, head: Optional[Node], new_node: Node, key: str) -> Node:
        """Helper function for insertion sort"""
        if not head:
            new_node.next = None
            new_node.prev = None
            return new_node
        
        if head.data[key] >= new_node.data[key]:
            new_node.next = head
            new_node.prev = None
            head.prev = new_node
            return new_node
        
        current = head
        while current.next and current.next.data[key] < new_node.data[key]:
            current = current.next
        
        new_node.next = current.next
        new_node.prev = current
        
        if current.next:
            current.next.prev = new_node
        current.next = new_node
        
        return head
    
    def export_to_csv_recursive(self, filename: str, current: Optional[Node] = None, 
                              file_handle=None, first_call: bool = True):
        """Recursive function to export linked list to CSV"""
        if first_call:
            if not self.head:
                return
            
            # Open file and write header
            with open(filename, 'w', newline='') as f:
                writer = csv.writer(f)
                if self.head.data:
                    writer.writerow(self.head.data.keys())
                self.export_to_csv_recursive(filename, self.head, f, False)
            return
        
        # Recursive case
        if current:
            with open(filename, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(current.data.values())
            self.export_to_csv_recursive(filename, current.next, None, False)

def get_cpu_usage():
    """Get current CPU usage percentage"""
    return psutil.cpu_percent(interval=0.1)

def get_memory_usage():
    """Get current memory usage in MB"""
    process = psutil.Process()
    return process.memory_info().rss / 1024 / 1024  # Convert to MB

def get_disk_usage():
    """Get disk I/O statistics"""
    disk_io = psutil.disk_io_counters()
    return {
        'read_bytes': disk_io.read_bytes if disk_io else 0,
        'write_bytes': disk_io.write_bytes if disk_io else 0,
        'read_count': disk_io.read_count if disk_io else 0,
        'write_count': disk_io.write_count if disk_io else 0
    }

def run_linux_performance_commands():
    """Run Linux performance monitoring commands"""
    print("\n=== LINUX PERFORMANCE COMMANDS ===")
    
    commands = [
        ["mpstat", "1", "3"],  # CPU statistics
        ["iostat", "-x", "1", "3"],  # Disk I/O statistics
        ["vmstat", "1", "3"],  # Memory and system statistics
        ["pidstat", "1", "3"]  # Process statistics
    ]
    
    for cmd in commands:
        try:
            print(f"\n--- Running: {' '.join(cmd)} ---")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            print(result.stdout)
            if result.stderr:
                print("STDERR:", result.stderr)
        except subprocess.TimeoutExpired:
            print("Command timed out")
        except FileNotFoundError:
            print(f"Command not found: {cmd[0]}")
        except Exception as e:
            print(f"Error running command: {e}")

def measure_sort_performance(sort_func, linked_list: LinkedList, key: str, sort_name: str):
    """Measure comprehensive performance for sorting algorithm"""
    print(f"\n--- {sort_name} Performance Measurement ---")
    
    initial_cpu = get_cpu_usage()
    initial_memory = get_memory_usage()
    initial_disk = get_disk_usage()
    

    tracemalloc.start()
    start_time = time.time()
    start_cpu_time = time.process_time()
    

    cpu_usages = []
    def monitor_cpu():
        cpu_usages.append(get_cpu_usage())
    

    import threading
    monitor_thread = threading.Thread(target=lambda: [monitor_cpu() for _ in range(50)])
    monitor_thread.start()

    sort_func(linked_list, key)
    

    monitor_thread.join()
    
   
    end_cpu_time = time.process_time()
    end_time = time.time()
    final_disk = get_disk_usage()
    
   
    current_memory, peak_memory = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    # Calculate metrics
    real_time = end_time - start_time
    cpu_time = end_cpu_time - start_cpu_time
    avg_cpu_usage = sum(cpu_usages) / len(cpu_usages) if cpu_usages else 0
    max_cpu_usage = max(cpu_usages) if cpu_usages else 0
    
    # Disk usage
    disk_read = final_disk['read_bytes'] - initial_disk['read_bytes']
    disk_write = final_disk['write_bytes'] - initial_disk['write_bytes']
    
    print(f"Real time: {real_time:.4f} seconds")
    print(f"CPU time: {cpu_time:.4f} seconds")
    print(f"Average CPU usage: {avg_cpu_usage:.2f}%")
    print(f"Maximum CPU usage: {max_cpu_usage:.2f}%")
    print(f"Current memory: {current_memory / 10**6:.2f} MB")
    print(f"Peak memory: {peak_memory / 10**6:.2f} MB")
    print(f"Disk read: {disk_read} bytes")
    print(f"Disk write: {disk_write} bytes")
    
    return {
        'real_time': real_time,
        'cpu_time': cpu_time,
        'avg_cpu_usage': avg_cpu_usage,
        'max_cpu_usage': max_cpu_usage,
        'current_memory': current_memory,
        'peak_memory': peak_memory,
        'disk_read': disk_read,
        'disk_write': disk_write
    }

def load_csv_to_linkedlist(filename: str) -> LinkedList:
    """Load CSV data into linked list"""
    linked_list = LinkedList()
    
    try:
        with open(filename, 'r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                linked_list.append(row)
        print(f"Loaded {linked_list.size} records from {filename}")
    except FileNotFoundError:
        print(f"Error: File {filename} not found")
        sys.exit(1)
    
    return linked_list

def main():
    # Check if file exists
    csv_file = "student-data.csv"
    if not os.path.exists(csv_file):
        print(f"Please download student-data.csv to the current directory")
        print("URL: https://www.kaggle.com/datasets/kellygakii/student-data-csv")
        return
    
    # Load data
    print("Loading data into memory database...")
    original_list = load_csv_to_linkedlist(csv_file)
    

    sort_key = "age"  
    

    linked_list_bubble = load_csv_to_linkedlist(csv_file)
    linked_list_insertion = load_csv_to_linkedlist(csv_file)
    
    # Measure bubble sort performance
    bubble_results = measure_sort_performance(
        lambda ll, key: ll.bubble_sort(key), 
        linked_list_bubble, sort_key, "Bubble Sort"
    )
    
    # Export bubble sorted data
    linked_list_bubble.export_to_csv_recursive("bubble_sorted.csv")
    print("Bubble sorted data exported to bubble_sorted.csv")
    
    # Measure insertion sort performance
    insertion_results = measure_sort_performance(
        lambda ll, key: ll.insertion_sort(key), 
        linked_list_insertion, sort_key, "Insertion Sort"
    )
    
    # Export insertion sorted data
    linked_list_insertion.export_to_csv_recursive("insertion_sorted.csv")
    print("Insertion sorted data exported to insertion_sorted.csv")
    
    # Performance comparison
    print("\n" + "="*50)
    print("PERFORMANCE COMPARISON")
    print("="*50)
    
    print(f"\nBubble Sort Results:")
    print(f"  Time: {bubble_results['real_time']:.4f}s (Real), {bubble_results['cpu_time']:.4f}s (CPU)")
    print(f"  CPU Usage: {bubble_results['avg_cpu_usage']:.2f}% (Avg), {bubble_results['max_cpu_usage']:.2f}% (Max)")
    print(f"  Memory: {bubble_results['peak_memory'] / 10**6:.2f}MB (Peak)")
    print(f"  Disk I/O: Read {bubble_results['disk_read']} bytes, Write {bubble_results['disk_write']} bytes")
    
    print(f"\nInsertion Sort Results:")
    print(f"  Time: {insertion_results['real_time']:.4f}s (Real), {insertion_results['cpu_time']:.4f}s (CPU)")
    print(f"  CPU Usage: {insertion_results['avg_cpu_usage']:.2f}% (Avg), {insertion_results['max_cpu_usage']:.2f}% (Max)")
    print(f"  Memory: {insertion_results['peak_memory'] / 10**6:.2f}MB (Peak)")
    print(f"  Disk I/O: Read {insertion_results['disk_read']} bytes, Write {insertion_results['disk_write']} bytes")
    
    print(f"\nComparison:")
    time_diff = insertion_results['real_time'] - bubble_results['real_time']
    if time_diff > 0:
        print(f"  Bubble Sort was {time_diff:.4f}s faster")
    else:
        print(f"  Insertion Sort was {-time_diff:.4f}s faster")
    
    cpu_diff = insertion_results['avg_cpu_usage'] - bubble_results['avg_cpu_usage']
    if cpu_diff > 0:
        print(f"  Bubble Sort used {cpu_diff:.2f}% less CPU on average")
    else:
        print(f"  Insertion Sort used {-cpu_diff:.2f}% less CPU on average")
    
    mem_diff = insertion_results['peak_memory'] - bubble_results['peak_memory']
    if mem_diff > 0:
        print(f"  Bubble Sort used {mem_diff / 10**6:.2f}MB less memory")
    else:
        print(f"  Insertion Sort used {-mem_diff / 10**6:.2f}MB less memory")
    
    # Run Linux performance commands
    run_linux_performance_commands()

if __name__ == "__main__":
    main()
