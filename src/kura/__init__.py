from pathlib import Path

import typer
import subprocess
import questionary

app = typer.Typer()

PROJECTS_DIR = Path.home() / "Kura Projects"


@app.command()
def setup():
    PROJECTS_DIR.mkdir(parents=True, exist_ok=True)

    typer.echo("Setup Kura")


@app.command()
def new(name: str | None = None):
    if not PROJECTS_DIR.exists():
        typer.echo("Kura hasn't been initialized. Run 'kura init'.", err=True)
        raise typer.Exit(code=1)

    placeholder = name or typer.prompt("Project Name")

    current_project_dir = PROJECTS_DIR / placeholder

    if current_project_dir.exists():
        typer.echo(f"Project '{placeholder}' already exists.", err=True)
        raise typer.Exit(code=1)

    current_project_dir.mkdir()
    (current_project_dir / "config.toml").touch()

    desc = typer.prompt("Short Description")

    template = questionary.select(
        "Select a template:",
        choices=["Python (uv)"],
        pointer=">",
        instruction="(Use arrow keys)",
    ).ask()

    match template:
        case "Python (uv)":
            subprocess.run(["uv", "init"], cwd=current_project_dir, check=True)

    git = typer.confirm("Add git?")

    if git:
        subprocess.run(["git", "init"], cwd=current_project_dir, check=True)

    (current_project_dir / "config.toml").write_text(
        f"""[project]
name = "{placeholder}"
description = "{desc}"
version = "0.1.0"

[project.paths]
# TODO: Add build systems

[commands]
# TODO: Add build systems

[git]
enabled = {"true" if git else "false"}
"""
    )

    typer.echo(f"Created project '{placeholder}'.")


if __name__ == "__main__":
    app()
