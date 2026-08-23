from html import escape
from string import Template
from typing import Mapping

from app.services.email.template_repository import load_template


def render_email_template(template_name: str, variables: Mapping[str, object]) -> str:
    template_content = load_template(template_name)

    escaped_variables = {key: escape(str(value), quote=True) for key, value in variables.items()}

    try:
        return Template(template_content).substitute(escaped_variables)
    except KeyError as error:
        missing_variable = error.args[0]

        raise ValueError(f"Missing email template variable: {missing_variable}") from error
