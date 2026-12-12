
import re
import socket
import ssl
from datetime import datetime, timezone
from urllib.parse import urlparse

import httpx


def validate_domain(domain: str):
    domain = domain.strip().lower()

    if "://" in domain or "/" in domain or "@" in domain:
        raise ValueError("Enter domain only, e.g. example.com")

    pattern = (
        r"(?=.{1,253}$)"
        r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+"
        r"[a-z]{2,63}"
    )

    if not re.fullmatch(pattern, domain):
        raise ValueError("Invalid domain")

    return domain


def check_dns(domain: str):
    try:
        addresses = sorted({
            item[4][0]
            for item in socket.getaddrinfo(
                domain,
                None,
                type=socket.SOCK_STREAM
            )
        })

        return {
            "status": "available",
            "addresses": addresses
        }

    except socket.gaierror:
        return {
            "status": "unavailable",
            "addresses": []
        }


async def check_https(domain: str):
    url = f"https://{domain}"

    try:
        async with httpx.AsyncClient(
            timeout=10,
            follow_redirects=False,
            trust_env=False
        ) as client:

            response = await client.get(
                url,
                headers={"User-Agent": "GAB-X-SPY/1.0"}
            )

        return {
            "https_available": True,
            "http_status": response.status_code,
            "redirect_location": response.headers.get("location")
        }

    except httpx.HTTPError:
        return {
            "https_available": False,
            "http_status": None,
            "redirect_location": None
        }


def check_certificate(domain: str):
    context = ssl.create_default_context()

    try:
        with socket.create_connection(
            (domain, 443),
            timeout=5
        ) as connection:

            with context.wrap_socket(
                connection,
                server_hostname=domain
            ) as secure_socket:

                certificate = secure_socket.getpeercert()

                expiry = certificate.get("notAfter")

                return {
                    "valid": True,
                    "expires": expiry
                }

    except Exception:
        return {
            "valid": False,
            "expires": None
        }


def security_headers(response_headers):
    expected = [
        "strict-transport-security",
        "content-security-policy",
        "x-content-type-options",
        "x-frame-options",
        "referrer-policy"
    ]

    return {
        header: header in response_headers
        for header in expected
    }


async def audit_domain(domain: str):
    domain = validate_domain(domain)

    dns = check_dns(domain)

    if dns["status"] != "available":
        return {
            "domain": domain,
            "checked_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "status": "DNS unavailable",
            "dns": dns
        }

    https = await check_https(domain)
    certificate = check_certificate(domain)

    headers = {}

    if https["https_available"]:
        try:
            async with httpx.AsyncClient(
                timeout=10,
                follow_redirects=False,
                trust_env=False
            ) as client:

                response = await client.get(
                    f"https://{domain}",
                    headers={"User-Agent": "GAB-X-SPY/1.0"}
                )

                headers = security_headers(
                    response.headers
                )

        except httpx.HTTPError:
            pass

    return {
        "domain": domain,
        "checked_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "dns": dns,
        "https": https,
        "certificate": certificate,
        "security_headers": headers,
        "notice": "Basic defensive checks only. Not a full security audit."
    }
