from pathlib import Path

TEMPLATE_DIRECTORY = Path(__file__).parent / "templates"


def load_template(template_name: str) -> str:
    if Path(template_name).name != template_name:
        raise ValueError("Invalid template name.")

    template_path = TEMPLATE_DIRECTORY / f"{template_name}.html"

    if not template_path.is_file():
        raise FileNotFoundError(f"Email template not found: {template_name}")

    return template_path.read_text(encoding="utf-8")
