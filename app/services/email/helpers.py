from pathlib import Path
from bs4 import BeautifulSoup

TEMPLATE_DIRECTORY = Path(__file__).parent / "templates"


def load_template(template_name: str) -> str:
    if Path(template_name).name != template_name:
        raise ValueError("Invalid template name.")

    template_path = TEMPLATE_DIRECTORY / f"{template_name}.html"

    if not template_path.is_file():
        raise FileNotFoundError(f"Email template not found: {template_name}")

    return template_path.read_text(encoding="utf-8")



def html_to_plain_text(body_html: str) -> str:
    """Convert the visible HTML email content into readable plain text."""
    soup = BeautifulSoup(body_html, "html.parser")

    # Unsichtbare Inhalte entfernen
    for element in soup(["script", "style", "head"]):
        element.decompose()

    # Linkziele ergänzen, sofern sie nicht bereits sichtbar sind
    for link in soup.find_all("a"):
        href = link.get("href", "").strip()
        visible_text = link.get_text(" ", strip=True)

        if href.startswith("http") and href not in visible_text:
            link.append(f" ({href})")

    lines = [
        line.strip()
        for line in soup.get_text(separator="\n").splitlines()
        if line.strip()
    ]

    return "\n\n".join(lines)