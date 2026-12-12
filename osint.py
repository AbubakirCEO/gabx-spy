
import re
import httpx
from urllib.parse import quote_plus, urlparse


SEARCH_ENGINES = {
    "DuckDuckGo": "https://html.duckduckgo.com/html/?q=",
    "Google": "https://www.google.com/search?q="
}


def validate_query(query: str):
    query = query.strip()

    if len(query) < 3:
        raise ValueError("Search query is too short")

    if len(query) > 300:
        raise ValueError("Search query is too long")

    return query


def build_search_links(query: str):
    query = validate_query(query)
    encoded = quote_plus(query)

    return [
        {
            "source": name,
            "url": base + encoded
        }
        for name, base in SEARCH_ENGINES.items()
    ]


async def search_duckduckgo(query: str, limit: int = 10):
    query = validate_query(query)
    limit = max(1, min(limit, 10))

    url = SEARCH_ENGINES["DuckDuckGo"] + quote_plus(query)

    headers = {
        "User-Agent": "GAB-X-SPY/1.0 (Public Research Tool)"
    }

    async with httpx.AsyncClient(
        timeout=15,
        follow_redirects=True
    ) as client:

        response = await client.get(url, headers=headers)
        response.raise_for_status()

    html = response.text

    pattern = re.compile(
        r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>',
        re.IGNORECASE | re.DOTALL
    )

    results = []

    for match in pattern.finditer(html):
        if len(results) >= limit:
            break

        link = match.group(1)
        title = re.sub(r"<[^>]+>", "", match.group(2))
        title = title.replace("&amp;", "&").strip()

        if link.startswith("http"):
            results.append({
                "title": title,
                "url": link
            })

    return results


def analyze_domain(domain: str):
    domain = domain.strip().lower()

    if (
        len(domain) > 253
        or "://" in domain
        or "/" in domain
        or "@" in domain
        or " " in domain
    ):
        raise ValueError("Enter a valid domain name")

    try:
        parsed = urlparse("https://" + domain)

        if not parsed.hostname or "." not in parsed.hostname:
            raise ValueError("Invalid domain")

        if not re.fullmatch(
            r"(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}",
            parsed.hostname
        ):
            raise ValueError("Invalid domain")

        return {
            "domain": parsed.hostname,
            "https_url": "https://" + parsed.hostname,
            "http_url": "http://" + parsed.hostname,
            "status": "validated"
        }

    except Exception as error:
        raise ValueError(str(error))


def get_research_sources(query: str):
    return {
        "query": validate_query(query),
        "sources": build_search_links(query),
        "notice": "Public information research only."
    }
