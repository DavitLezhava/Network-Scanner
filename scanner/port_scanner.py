import socket
from concurrent.futures import ThreadPoolExecutor, as_completed

COMMON_SERVICES = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
    53: "DNS", 80: "HTTP", 110: "POP3", 139: "NetBIOS",
    143: "IMAP", 443: "HTTPS", 445: "SMB", 3306: "MySQL",
    3389: "RDP", 5432: "PostgreSQL", 8080: "HTTP-Proxy"
}


def grab_banner(sock: socket.socket, ip: str, port: int) -> str:
    """Read initial service banner or send a minimal HTTP HEAD probe."""
    try:
        if port in (80, 8080):
            probe = f"HEAD / HTTP/1.1\r\nHost: {ip}\r\n\r\n".encode()
            sock.sendall(probe)
        banner = sock.recv(1024).decode("utf-8", errors="ignore").strip()
        # Return only the first line for clean reporting
        return banner.splitlines()[0] if banner else ""
    except Exception:
        return ""


def scan_single_port(ip: str, port: int, timeout: float = 1.0) -> dict | None:
    """Attempt a TCP handshake on a single port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        result = sock.connect_ex((ip, port))
        if result == 0:
            try:
                service = socket.getservbyport(port, "tcp")
            except OSError:
                service = COMMON_SERVICES.get(port, "unknown")

            banner = grab_banner(sock, ip, port)
            return {
                "port": port,
                "protocol": "tcp",
                "state": "open",
                "service": service,
                "banner": banner or "No banner returned"
            }
    return None


def scan_ports(ip: str, ports: list[int], max_threads: int = 50) -> list[dict]:
    """Scan a list of ports concurrently on a single target IP."""
    open_ports = []
    with ThreadPoolExecutor(max_workers=max_threads) as executor:
        futures = {
            executor.submit(scan_single_port, ip, port): port
            for port in ports
        }
        for future in as_completed(futures):
            port_info = future.result()
            if port_info:
                open_ports.append(port_info)

    return sorted(open_ports, key=lambda x: x["port"])