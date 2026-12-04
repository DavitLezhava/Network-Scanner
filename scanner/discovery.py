import socket
from scapy.layers.l2 import ARP, Ether
from scapy.all import srp


def get_hostname(ip: str) -> str:
    """Attempt reverse DNS lookup for a given IP address."""
    try:
        return socket.gethostbyaddr(ip)[0]
    except (socket.herror, socket.gaierror):
        return "Unknown"


def discover_hosts(network_cidr: str, timeout: int = 2) -> list[dict]:
    """
    Send ARP requests across a subnet and return active hosts.
    """
    arp_request = ARP(pdst=network_cidr)
    broadcast = Ether(dst="ff:ff:ff:ff:ff:ff")
    packet = broadcast / arp_request

    # srp() sends and receives packets at Layer 2 (Ethernet)
    answered_list = srp(packet, timeout=timeout, verbose=False)[0]

    active_hosts = []
    for _, received in answered_list:
        ip_addr = received.psrc
        active_hosts.append({
            "ip": ip_addr,
            "mac": received.hwsrc,
            "hostname": get_hostname(ip_addr),
            "open_ports": []
        })

    return active_hosts