# File Integrity & Tamper Detection Tool

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=flat&logo=python)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=flat&logo=windows)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)
![Category](https://img.shields.io/badge/Category-Security%20Tool-orange?style=flat)

> 🛡️ **Systems Engineering Project** — This tool demonstrates low-level file handling, cryptographic verification, and OS-level API interaction without external dependencies.

A lightweight, serverless **File Integrity Monitor (FIM)**. It creates a cryptographic baseline of a target directory and runs a background watchdog to detect unauthorized modifications, file injections, or deletions in real-time.

---

## Overview

Data integrity is the backbone of storage systems. This project replicates the core logic used in enterprise security tools (like Tripwire) but implemented in pure Python. It features:

* **SHA-256 Fingerprinting:** Uses chunk-based file reading (4KB buffers) to hash large files without memory spikes.
* **SQLite Persistence:** Stores file states in a local relational database (`integrity.db`), allowing checks to survive system reboots.
* **Windows API Integration:** Bypasses standard prints to trigger native **Windows Popups (User32.dll)** and **System Beeps** when a breach is detected.
* **Automated Watchdog:** A polling-based service that monitors the file system continuously.

Perfect for **security researchers**, **embedded systems students**, and engineers interested in **storage reliability**.

---

## 📸 Screenshots

### 1. Real-Time Tamper Detection
<img width="1021" height="233" alt="image" src="https://github.com/user-attachments/assets/ca4d21e5-aed3-4101-b36b-a6a63dbccad5" />


### 2. Windows API Alert System
<img width="1086" height="808" alt="image" src="https://github.com/user-attachments/assets/f071442f-a8bc-4b28-a92d-83be253969f6" />


---

## ⚡ Quick Start

### Prerequisites
* Windows 10/11
* Python 3.x installed
* No `pip install` required (Uses standard library)

### Installation
```bash
git clone [https://github.com/yourusername/file-integrity-tool.git](https://github.com/yourusername/file-integrity-tool.git)
cd file-integrity-tool
