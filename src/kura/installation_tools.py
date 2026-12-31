import shutil
from pathlib import Path

import typer

import kura.config

app = typer.Typer()

CONFIG = kura.config.load_config()
TEMPLATE_DIR = Path.home() / ".config/kura/templates"

if kura.config.CONFIG_FILE.exists():
    projects_dir = Path(CONFIG["projects_dir"])
else:
    projects_dir = Path.home() / "Kura Projects"

@app.command()
def setup():
    global projects_dir

    projects_dir = Path(
        typer.prompt(
            "Path to install kura",
            default="~/Kura Projects",
            show_default=True,
        )
    ).expanduser().resolve()

    if projects_dir.exists():
        typer.echo("Kura already setup at that location", err=True)
        raise typer.Exit(code=1)

    kura.config.save_config(projects_dir)
    projects_dir.mkdir(parents=True)

    typer.echo(f"Setup Kura at {projects_dir!s}")


@app.command()
def uninstall():
    config = kura.config.load_config()

    if not config:
        typer.echo("Kura isn't setup.", err=True)
        raise typer.Exit(code=1)

    projects_dir = Path(config["projects_dir"]).expanduser().resolve()
    config_dir = kura.config.CONFIG_DIR

    typer.echo("The following directories will be deleted:")
    typer.echo(f"  Projects: {projects_dir}")
    typer.echo(f"  Config:   {config_dir}")
    typer.echo(typer.style("THIS WILL DELETE EVERY PROJECT MADE WITHIN KURA, PLEASE BACKUP EVERYTHING BEFORE DELETION", fg=typer.colors.RED, bold=True))

    if not typer.confirm("Are you sure you want to uninstall Kura?"):
        raise typer.Abort()

    if projects_dir.exists():
        shutil.rmtree(projects_dir)

    if config_dir.exists():
        shutil.rmtree(config_dir)

    typer.echo("Kura successfully uninstalled.")
    
    