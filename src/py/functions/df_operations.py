import ipaddress
import re
import socket
from urllib.parse import unquote, urljoin, urlparse

import requests


def clean_url(url):
    """Remove espaços e barras finais de uma URL."""
    return url.strip().rstrip("/")


def _ip_is_public(ip):
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
        ip = ip.ipv4_mapped
    if any(
        (
            ip.is_multicast,
            ip.is_unspecified,
            ip.is_loopback,
            ip.is_link_local,
            ip.is_reserved,
            ip.is_private,
        )
    ):
        return False
    if isinstance(ip, ipaddress.IPv4Address) and ip in ipaddress.ip_network("100.64.0.0/10"):
        return False
    is_global = getattr(ip, "is_global", None)
    if is_global is not None:
        return bool(is_global)
    return True


def _parse_ip(host):
    """Aceita a forma canônica e atalhos que o requests também conecta."""
    candidate = host
    for _ in range(3):
        decoded = unquote(candidate)
        if decoded == candidate:
            break
        candidate = decoded
    try:
        candidate.encode("idna")
    except UnicodeError:
        return ipaddress.ip_address("0.0.0.0")
    try:
        return ipaddress.ip_address(candidate)
    except ValueError:
        pass
    if ":" in candidate:
        return None
    try:
        return ipaddress.ip_address(socket.inet_aton(candidate))
    except OSError:
        return None


def validate_url(url):
    """
    Retorna True se a URL é http(s) público, com host e sem credencial.
    Rejeita localhost, rede local e IP de metadados.
    """
    if url is None:
        return False
    cleaned = clean_url(str(url))
    if not cleaned or re.search(r"\s", cleaned):
        return False
    parsed = urlparse(cleaned)
    if parsed.scheme not in ("http", "https") or parsed.username or parsed.password:
        return False
    host = parsed.hostname
    if not host:
        return False
    host = host.lower().rstrip(".")
    if host in {
        "localhost",
        "localhost.localdomain",
        "metadata.google.internal",
        "metadata.google",
        "host.docker.internal",
    }:
        return False
    if host.endswith((".localhost", ".local", ".internal")) or host.isdigit():
        return False
    ip = _parse_ip(host)
    if ip is None:
        return True
    return _ip_is_public(ip)


def attach_public_url_guard(session):
    """Impede que um redirect leve a requisição para um alvo rejeitado por validate_url."""

    def _hook(response, *args, **kwargs):
        if getattr(response, "is_redirect", False) or getattr(response, "is_permanent_redirect", False):
            location = response.headers.get("Location", "")
            base = getattr(response, "url", None) or ""
            target = urljoin(base, location) if base else location
            if not validate_url(target):
                parsed = urlparse(target)
                if parsed.username or parsed.password:
                    target = f"{parsed.scheme}://{parsed.hostname or ''}/"
                raise requests.exceptions.InvalidURL(
                    f"redirecionamento bloqueado para {target}"
                )
        return response

    session.hooks["response"].append(_hook)
    return session
