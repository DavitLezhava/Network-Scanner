# 🔍 Modular Python Network Scanner

A lightweight, multi-threaded command-line network and port scanner built in Python. Designed for cybersecurity learners and network administrators to understand host discovery, TCP port scanning, banner grabbing, and structured reporting under the hood.

> **⚠️ Legal & Ethical Disclaimer:** This tool is intended strictly for educational purposes and authorized network auditing. Only run this scanner on networks and devices you own or have explicit written permission to test. Unauthorized scanning is illegal.

## ✨ Features

* **Layer-2 ARP Host Discovery:** Sends ARP broadcast requests to accurately detect active devices on a local subnet (bypassing standard ICMP ping blocks).

* **Hostname Resolution:** Performs reverse DNS lookups to identify device hostnames alongside IP and MAC addresses.

* **Multi-Threaded TCP Port Scanning:** Uses `ThreadPoolExecutor` for fast, concurrent TCP connect scans across custom port lists or ranges.

* **Service Detection & Banner Grabbing:** Maps open ports to common services and extracts initial service banners (including HTTP `HEAD` probes).

* **Structured JSON Export:** Saves scan metadata, discovered hosts, and open port details into clean JSON reports.

* **Rich CLI Interface:** Displays clean, color-coded terminal tables powered by `rich` and `argparse`.

## 📁 Project Structure

```
Network-Scanner/
├── scanner/
│   ├── __init__.py       # Package initialization
│   ├── discovery.py      # Layer-2 ARP discovery & reverse DNS lookup
│   ├── port_scanner.py   # Multi-threaded TCP port scanner & banner grabber
│   └── exporter.py       # JSON report generator
├── main.py               # CLI entry point
├── requirements.txt      # Python dependencies
└── README.md             # Project documentation

```

## 🛠️ Prerequisites & Installation

Clone or navigate into your project directory and set up a virtual environment:

```
# Create and activate virtual environment (Windows PowerShell)
python -m venv venv
.\venv\Scripts\activate

# Create and activate virtual environment (Linux / macOS)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

```

## 🚀 Usage

Open your terminal **as Administrator** (Windows) or use **`sudo`** (Linux/macOS).

### Command-Line Arguments

| Flag | Long Flag | Description | Required | 
| ----- | ----- | ----- | ----- | 
| `-t` | `--target` | Target subnet in CIDR notation (e.g., `192.168.1.0/24`) | **Yes** | 
| `-p` | `--ports` | Comma-separated ports or range (default: common ports) | No | 
| `-o` | `--output` | File path to export scan results as JSON | No | 
| `-h` | `--help` | Show help message and exit | No | 

### Examples

**1. Basic subnet scan (scans default common ports):**

```
py main.py -t 192.168.1.0/24

```

**2. Scan a specific port range:**

```
py main.py -t 192.168.1.0/24 -p 1-1024

```

**3. Scan targeted ports and export results to JSON:**

```
py main.py -t 192.168.1.0/24 -p 21,22,80,443,445,3389 -o reports/scan_results.json

```

*(On Linux/macOS, run with `sudo ./venv/bin/python main.py -t 192.168.1.0/24`)*

## 📄 Sample JSON Output

When using the `-o` flag, the scanner outputs structured JSON ready for SIEM ingestion or custom scripts:

```
{
    "scan_metadata": {
        "target": "192.168.1.0/24",
        "timestamp_utc": "2026-12-04T18:15:00.123456+00:00",
        "total_hosts_up": 2
    },
    "hosts": [
        {
            "ip": "192.168.1.1",
            "mac": "aa:bb:cc:dd:ee:ff",
            "hostname": "router.local",
            "open_ports": [
                {
                    "port": 53,
                    "protocol": "tcp",
                    "state": "open",
                    "service": "domain",
                    "banner": "No banner returned"
                },
                {
                    "port": 80,
                    "protocol": "tcp",
                    "state": "open",
                    "service": "http",
                    "banner": "HTTP/1.1 200 OK"
                }
            ]
        }
    ]
}
```