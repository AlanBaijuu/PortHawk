#!/usr/bin/env python3
"""
porthawk.py - A simple multithreaded TCP connect port scanner.

Only scan systems you own or have explicit permission to test.

Examples:
    python porthawk.py 127.0.0.1
    python porthawk.py scanme.nmap.org -p 1-1024
    python porthawk.py 192.168.1.10 -p 22,80,443,8000-8100 -t 200 --banner
    python porthawk.py 192.168.1.10 -p 1-65535 -o results.json
"""

import argparse
import json
import socket
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed


def parse_ports(spec: str) -> list[int]:
    """Turn '22,80,100-200' into a sorted list of unique port numbers."""
    ports = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start, end = part.split("-", 1)
            start, end = int(start), int(end)
            if start > end:
                start, end = end, start
            ports.update(range(start, end + 1))
        else:
            ports.add(int(part))
    invalid = [p for p in ports if not 1 <= p <= 65535]
    if invalid:
        raise ValueError(f"Ports must be between 1 and 65535 (got {invalid[0]})")
    return sorted(ports)


def grab_banner(sock: socket.socket) -> str:
    """Try to read a short banner from an open connection."""
    try:
        sock.settimeout(1.0)
        # Some services (HTTP) only talk after being poked.
        sock.sendall(b"\r\n")
        data = sock.recv(128)
        return data.decode("utf-8", errors="replace").strip().splitlines()[0][:80]
    except (OSError, IndexError):
        return ""


def scan_port(host: str, port: int, timeout: float, banner: bool) -> dict | None:
    """Return info about the port if it's open, else None."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(timeout)
            if sock.connect_ex((host, port)) != 0:
                return None
            try:
                service = socket.getservbyport(port, "tcp")
            except OSError:
                service = "unknown"
            result = {"port": port, "service": service}
            if banner:
                result["banner"] = grab_banner(sock)
            return result
    except OSError:
        return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Simple TCP port scanner")
    parser.add_argument("target", help="Hostname or IPv4 address to scan")
    parser.add_argument("-p", "--ports", default="1-1024",
                        help="Ports to scan, e.g. 22,80,443 or 1-1024 (default: 1-1024)")
    parser.add_argument("-t", "--threads", type=int, default=100,
                        help="Number of concurrent threads (default: 100)")
    parser.add_argument("--timeout", type=float, default=0.5,
                        help="Per-port timeout in seconds (default: 0.5)")
    parser.add_argument("--banner", action="store_true",
                        help="Attempt to grab service banners from open ports")
    parser.add_argument("-o", "--output", help="Save results to a JSON file")
    args = parser.parse_args()

    try:
        ports = parse_ports(args.ports)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2

    try:
        ip = socket.gethostbyname(args.target)
    except socket.gaierror:
        print(f"Error: could not resolve '{args.target}'", file=sys.stderr)
        return 2

    print(f"Scanning {args.target} ({ip}) - {len(ports)} ports, {args.threads} threads")
    start = time.time()
    open_ports = []

    try:
        with ThreadPoolExecutor(max_workers=args.threads) as pool:
            futures = [pool.submit(scan_port, ip, p, args.timeout, args.banner)
                       for p in ports]
            for future in as_completed(futures):
                result = future.result()
                if result:
                    open_ports.append(result)
                    line = f"  [OPEN] {result['port']:>5}/tcp  {result['service']}"
                    if result.get("banner"):
                        line += f"  | {result['banner']}"
                    print(line)
    except KeyboardInterrupt:
        print("\nInterrupted by user.")

    open_ports.sort(key=lambda r: r["port"])
    elapsed = time.time() - start
    print(f"\nDone in {elapsed:.2f}s - {len(open_ports)} open port(s) found.")

    if args.output:
        report = {
            "target": args.target,
            "ip": ip,
            "scanned_ports": len(ports),
            "duration_seconds": round(elapsed, 2),
            "open_ports": open_ports,
        }
        with open(args.output, "w") as f:
            json.dump(report, f, indent=2)
        print(f"Results saved to {args.output}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
