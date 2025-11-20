import os
import hashlib
import sqlite3
import argparse
import time
import ctypes   # Allows us to talk to Windows DLLs (for the popup)
import winsound # Allows us to make system beeps
from datetime import datetime

# --- CONFIGURATION ---
DB_NAME = "integrity.db"

# --- CORE FUNCTIONS ---

def calculate_hash(filepath):
    """
    Reads a file in 4KB chunks and returns its SHA-256 hash.
    This prevents memory crashes on large files.
    """
    sha256_hash = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            # Read file in 4KB blocks
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except (PermissionError, FileNotFoundError):
        return None
    
def trigger_alert(title, message):
    """
    Triggers a Windows system beep and a popup window.
    This runs natively on Windows without external libraries.
    """
    # 1. Audio Alert: Frequency 2500Hz (high pitch), Duration 1000ms (1 sec)
    # This is blocking (code waits for beep to finish), which ensures attention.
    print("\a") # Console bell as backup
    try:
        winsound.Beep(2500, 1000) 
    except RuntimeError:
        pass # Ignore if sound drivers fail

    # 2. Visual Alert: Windows Message Box
    # 0x10 = "Critical Stop" icon
    # 0x0  = "OK" button
    ctypes.windll.user32.MessageBoxW(0, message, title, 0x10 | 0x0)

def init_db():
    """Connects to DB and creates table if not exists."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS files (
            path TEXT PRIMARY KEY,
            hash TEXT,
            last_checked TIMESTAMP
        )
    ''')
    conn.commit()
    return conn

def update_baseline(directory, conn):
    """Scans the folder and saves the initial state (hashes) to DB."""
    cursor = conn.cursor()
    abs_directory = os.path.abspath(directory)
    print(f"--- INITIALIZING BASELINE FOR: {abs_directory} ---")
    
    count = 0
    for root, _, files in os.walk(abs_directory):
        for file in files:
            filepath = os.path.join(root, file)
            file_hash = calculate_hash(filepath)
            
            if file_hash:
                cursor.execute('''
                    INSERT OR REPLACE INTO files (path, hash, last_checked)
                    VALUES (?, ?, ?)
                ''', (filepath, file_hash, datetime.now()))
                print(f"[INDEXED] {file}")
                count += 1
    
    conn.commit()
    print(f"\nDone. {count} files indexed in database.")

def check_integrity(directory, conn):
    """Compares current file state against the database."""
    cursor = conn.cursor()
    abs_directory = os.path.abspath(directory)
    print(f"--- CHECKING INTEGRITY FOR: {abs_directory} ---\n")
    
    # 1. Load Baseline
    cursor.execute("SELECT path, hash FROM files")
    # Create a dictionary for O(1) lookups: {'path': 'hash'}
    db_files = {row[0]: row[1] for row in cursor.fetchall()}
    
    current_files_on_disk = set()
    issues_found = 0
    
    # 2. Scan Disk
    for root, _, files in os.walk(abs_directory):
        for file in files:
            filepath = os.path.join(root, file)
            current_files_on_disk.add(filepath)
            
            current_hash = calculate_hash(filepath)
            stored_hash = db_files.get(filepath)
            
            # CASE 1: New File
            if filepath not in db_files:
                print(f"[!] NEW FILE DETECTED: {filepath}")
                issues_found += 1
            
            # CASE 2: Modified File
            elif current_hash != stored_hash:
                print(f"[!!!] FILE MODIFIED: {filepath}")
                print(f"      Expected: {stored_hash}")
                print(f"      Actual:   {current_hash}")
                issues_found += 1
    
    # 3. Check for Deletions (File in DB but not on Disk)
    for db_path in db_files:
        if db_path not in current_files_on_disk:
            # Ensure we only flag files belonging to this directory
            if db_path.startswith(abs_directory):
                print(f"[X] FILE DELETED: {db_path}")
                issues_found += 1

    if issues_found == 0:
        print("✅ System Clean. No changes detected.")
    else:
        message = f"WARNING: {issues_found} security anomalies detected!\nCheck command line for details."
        print(f"\n⚠️  {message}")
        
        # --- TRIGGER THE WINDOWS ALERT ---
        trigger_alert("Integrity Breach Detected", message)
        
def monitor_loop(directory, conn, interval=10):
    """
    Runs the integrity check repeatedly every 'interval' seconds.
    Stops gracefully when the user presses Ctrl+C.
    """
    print(f"--- MONITORING STARTED: {directory} ---")
    print(f"--- Checking every {interval} seconds. Press Ctrl+C to stop. ---\n")
    
    try:
        while True:
            # Run the check
            check_integrity(directory, conn)
            
            # Wait for the next cycle
            time.sleep(interval)
            print("-" * 40) # Visual separator for the terminal
            
    except KeyboardInterrupt:
        print("\n\n[STOPPED] Monitoring halted by user.")
        
 # --- MAIN EXECUTION ---
def main():
    parser = argparse.ArgumentParser(description="File Integrity Monitor")
    # Add 'monitor' to the choices
    parser.add_argument("action", choices=["init", "check", "monitor"], help="Action: 'init', 'check', or 'monitor'")
    parser.add_argument("--dir", required=True, help="Target directory to monitor")
    parser.add_argument("--interval", type=int, default=10, help="Seconds between checks (only for monitor mode)")
    
    args = parser.parse_args()
    
    conn = init_db()
    
    if args.action == "init":
        update_baseline(args.dir, conn)
    elif args.action == "check":
        check_integrity(args.dir, conn)
    elif args.action == "monitor":
        monitor_loop(args.dir, conn, interval=args.interval)
        
    conn.close()

if __name__ == "__main__":
    main()