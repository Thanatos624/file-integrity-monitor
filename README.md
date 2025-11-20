🛡️ File Integrity Monitor (FIM)
A lightweight, dependency-free File Integrity & Tamper Detection Tool written in Python. This tool uses cryptographic hashing (SHA-256) to create a secure baseline of a file system and continuously monitors for unauthorized modifications, deletions, or new file creations.

🚀 Why This Project?
In the storage and security industry (e.g., Western Digital, SanDisk, Cybersecurity), data integrity is paramount. This project demonstrates core systems programming concepts:

Memory Efficiency: Reads files in 4KB chunks to handle large files without RAM spikes.

Collision Resistance: Uses SHA-256 to ensure even single-bit flips are detected.

Persistence: Uses SQLite to maintain state across system reboots.

OS Interaction: Utilizes Windows API (ctypes) for low-level system alerts.

✨ Features
Baseline Creation: detailed snapshot of directory state.

Tamper Detection: Identifies Modified, New, and Deleted files.

Real-Time Monitoring: Automated watchdog mode (--monitor).

System Alerts: Native Windows Popups and Audio Beeps using ctypes and winsound.

Zero Dependencies: Runs on standard Python libraries (os, hashlib, sqlite3).

🛠️ Installation
No external libraries (pip install) are required.

Clone the repository:

Bash

git clone https://github.com/Thanatos624/file-integrity-monitor.git
cd file-integrity-monitor
Ensure Python is installed:

Bash

python --version
💻 Usage
1. Initialize the Baseline
Tell the tool to "learn" the current state of a specific directory.

Bash

python integrity_tool.py init --dir ./sensitive_data
2. Manual Check
Run a one-time scan to verify integrity against the database.

Bash

python integrity_tool.py check --dir ./sensitive_data
3. Automated Monitor Mode (Watchdog)
Run the tool in the background. It checks every 10 seconds and triggers a system alert if a breach occurs.

Bash

python integrity_tool.py monitor --dir ./sensitive_data
🧠 Technical Architecture
Hashing Strategy
Instead of loading a file into memory (which fails for 10GB+ files), the tool uses a buffered read approach:

Python

# Code Snippet: Reading in 4KB Blocks
with open(filepath, "rb") as f:
    for byte_block in iter(lambda: f.read(4096), b""):
        sha256_hash.update(byte_block)
Alerting Mechanism
The tool bypasses standard print statements for critical alerts, interacting directly with the Windows User32 DLL:

Python

# Code Snippet: Windows API Call
ctypes.windll.user32.MessageBoxW(0, message, "Integrity Breach", 0x10)
🔮 Future Improvements
Event-Driven Monitoring: Replace polling with ReadDirectoryChangesW (Windows) or inotify (Linux) for instant detection.

Email/SMS Alerts: Integration with SMTP for remote notifications.

Hash Salting: Adding a secret salt to prevent pre-computed hash attacks.