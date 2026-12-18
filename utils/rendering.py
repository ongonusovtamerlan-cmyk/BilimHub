from string import Template
from fastapi.responses import HTMLResponse
from config import TEMPLATES_DIR


def render_page(filename, **values):
    template = Template(
        (TEMPLATES_DIR / filename).read_text(
            encoding="utf-8"
        )
    )

    return HTMLResponse(
        template.substitute(**values),
        headers={"Cache-Control": "no-store"}
    )