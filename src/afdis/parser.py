from bs4 import BeautifulSoup


def html_to_text(html: str) -> str:
    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    # Remove non-content elements
    for tag in soup([
        "script",
        "style",
        "noscript",
    ]):
        tag.decompose()

    text = soup.get_text(
        "\n",
        strip=True
    )

    lines = []

    for line in text.splitlines():
        clean_line = " ".join(
            line.split()
        )

        if clean_line:
            lines.append(clean_line)

    return "\n".join(lines)