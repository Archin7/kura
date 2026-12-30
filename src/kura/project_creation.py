import shutil
import subprocess
from pathlib import Path

import questionary
import typer

import kura.config

app = typer.Typer()

CONFIG = kura.config.load_config()

if kura.config.CONFIG_FILE.exists():
    projects_dir = Path(CONFIG["projects_dir"])

projects_dir = Path.home() / "Kura Projects"


@app.command()
def setup():
    projects_dir = Path(typer.prompt("Path to install kura", default="~/Kura Projects", show_default=True)).expanduser().resolve()
    kura.config.save_config(projects_dir)
    
    if projects_dir.exists():
        typer.echo("Kura already setup at that location", err=True)
        raise typer.Exit(code=1)
    
    projects_dir.mkdir(parents=True)

    typer.echo(f"Setup Kura at {projects_dir!s}")


@app.command()
def new(name: str | None = None):
    if not projects_dir.exists():
        typer.echo("Kura hasn't been initialized. Run 'kura setup'.", err=True)
        raise typer.Exit(code=1)

    placeholder = name or typer.prompt("Project Name")

    current_project_dir = projects_dir / placeholder

    if current_project_dir.exists():
        typer.echo(f"Project '{placeholder}' already exists.", err=True)
        raise typer.Exit(code=1)

    current_project_dir.mkdir()
    (current_project_dir / "kura.toml").touch()

    desc = typer.prompt("Short Description")

    template = questionary.select(
        "Select a template:",
        choices=["Python (uv)", "C (CMake)"],
        pointer=">",
        instruction="(Use arrow keys)",
    ).ask()

    git = typer.confirm("Add git?")
    
    match template:
        case "Python (uv)":
            subprocess.run(["uv", "init", "--name", placeholder, "--python", "3.13"], cwd=current_project_dir, check=True)
        case "C (CMake)":
            template_dir = Path(__file__).parent / "templates" / "c"

            shutil.copytree(template_dir, current_project_dir, dirs_exist_ok=True)

    if git:
        subprocess.run(["git", "init"], cwd=current_project_dir, check=True)
        
    template = (Path(__file__).resolve().parents[2] / "templates" / "template.toml").read_text()
        
    content = template.format(
        name=placeholder,
        description=desc,
        git="true" if git else "false"
    )

    (current_project_dir / "kura.toml").write_text(content)

    typer.echo(f"Created project '{placeholder}'.")


def main():
    app()
