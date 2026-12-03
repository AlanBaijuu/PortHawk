# 🦅 PortHawk

**A fast, lightweight, multithreaded TCP port scanner written in Python.**

PortHawk checks which TCP ports are open on a host you own or are authorized to test. It has zero dependencies, runs anywhere Python runs, and can export results to JSON.

---

## ✨ Features

- Multithreaded TCP connect scanning
- Flexible port selection (`22,80,443`, `1-1024`, or a mix)
- Service name detection for open ports
- Optional banner grabbing (`--banner`)
- JSON export (`-o results.json`)
- No third-party dependencies

## 📋 Requirements

- Python **3.10 or newer**
- Works on Windows, macOS, and Linux

Check your Python version:

```bash
python --version
```

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/porthawk.git
cd porthawk
```

### 2. (Optional) Create a virtual environment

**Linux / macOS**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell)**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

### 3. Install requirements

```bash
pip install -r requirements.txt
```

> PortHawk only uses the standard library, so this step installs nothing extra. It is included for completeness and future development tools.

### 4. Run it

```bash
python porthawk.py --help
```

## 🧪 Usage

```bash
# Scan the default ports (1-1024)
python porthawk.py 127.0.0.1

# Scan a specific range
python porthawk.py 192.168.1.10 -p 1-65535

# Scan selected ports with more threads
python porthawk.py 192.168.1.10 -p 22,80,443,8000-8100 -t 200

# Grab banners and save results to JSON
python porthawk.py 192.168.1.10 -p 22,80,443 --banner -o results.json
```

### Options

| Option | Description | Default |
|---|---|---|
| `target` | Hostname or IPv4 address to scan | required |
| `-p, --ports` | Ports to scan (e.g. `22,80,443` or `1-1024`) | `1-1024` |
| `-t, --threads` | Number of concurrent threads | `100` |
| `--timeout` | Per-port timeout in seconds | `0.5` |
| `--banner` | Try to grab service banners | off |
| `-o, --output` | Save results to a JSON file | none |

### Example output

```
Scanning 127.0.0.1 (127.0.0.1) - 1024 ports, 100 threads
  [OPEN]    22/tcp  ssh
  [OPEN]    80/tcp  http

Done in 0.84s - 2 open port(s) found.
```

## ⚠️ Legal Disclaimer

Only scan systems you own or have **explicit written permission** to test. Unauthorized port scanning may violate laws or terms of service in your jurisdiction. The authors accept no liability for misuse.

## 🗺️ Roadmap

- [ ] UDP scanning
- [ ] IPv6 support
- [ ] Subnet (CIDR) scanning
- [ ] Risky-port warnings (Telnet, SMB, etc.)
- [ ] Simple GUI / web interface

## 🤝 Contributing

Contributions are welcome!

```bash
git checkout -b feature/my-feature
git commit -m "Add my feature"
git push origin feature/my-feature
```

Then open a Pull Request.

## 📄 License

Released under the [MIT License](LICENSE).
