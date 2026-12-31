import typer

from kura.build_management import app as bm_app
from kura.installation_tools import app as misc_app
from kura.project_creation import app as pc_app


def main() -> None:
    app = typer.Typer()
    
    app.add_typer(pc_app, name="")
    app.add_typer(misc_app, name="")
    app.add_typer(bm_app, name="")
    
    app()