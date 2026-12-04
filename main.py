import argparse
import sys
from rich.console import Console
from rich.table import Table

from scanner.discovery import discover_hosts
from scanner.port_scanner import scan_ports
from scanner.exporter import export_to_json

console = Console()


def parse_ports(port_arg: str) -> list[int]:
    """Parse port strings like '22,80,443' or '1-1024' into a list of ints."""
    ports = set()
    for part in port_arg.split(","):
        if "-" in part:
            start, end = map(int, part.split("-"))
            ports.update(range(start, end + 1))
        else:
            ports.add(int(part))
    return sorted(ports)


def display_results(hosts: list[dict]) -> None:
    """Render discovered hosts and open ports in a terminal table."""
    if not hosts:
        console.print("[yellow]No active hosts discovered.[/yellow]")
        return

    table = Table(title="Network Scan Results", show_lines=True)
    table.add_column("IP Address", style="cyan", no_wrap=True)
    table.add_column("MAC Address", style="magenta")
    table.add_column("Hostname", style="green")
    table.add_column("Open Ports & Services", style="white")

    for host in hosts:
        if host["open_ports"]:
            port_lines = [
                f"[bold]{p['port']}/tcp[/bold] ({p['service']}) - {p['banner']}"
                for p in host["open_ports"]
            ]
            ports_str = "\n".join(port_lines)
        else:
            ports_str = "[dim]None found[/dim]"

        table.add_row(host["ip"], host["mac"], host["hostname"], ports_str)

    console.print(table)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Modular Python Network & Port Scanner"
    )
    parser.add_argument(
        "-t", "--target", required=True,
        help="Target subnet in CIDR notation (e.g., 192.168.1.0/24)"
    )
    parser.add_argument(
        "-p", "--ports", default="21,22,23,25,53,80,139,443,445,3306,3389,8080",
        help="Comma-separated ports or range (e.g., 1-1000 or 22,80,443)"
    )
    parser.add_argument(
        "-o", "--output",
        help="File path to export results as JSON (e.g., reports/scan.json)"
    )
    args = parser.parse_args()

    try:
        ports_to_scan = parse_ports(args.ports)
    except ValueError:
        console.print("[red]Invalid port format. Use '22,80' or '1-1024'.[/red]")
        sys.exit(1)

    console.print(f"[bold blue][*][/bold blue] Discovering hosts on {args.target}...")
    try:
        hosts = discover_hosts(args.target)
    except PermissionError:
        console.print("[red]Permission denied: ARP scanning requires sudo/Administrator.[/red]")
        sys.exit(1)

    console.print(f"[bold green][+][/bold green] Found {len(hosts)} active host(s). Scanning ports...")

    for host in hosts:
        host["open_ports"] = scan_ports(host["ip"], ports_to_scan)

    display_results(hosts)

    if args.output:
        saved_path = export_to_json(args.target, hosts, args.output)
        console.print(f"[bold green][+][/bold green] Report exported to {saved_path}")


if __name__ == "__main__":
    main()