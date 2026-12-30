import importlib.util
import shutil
import tempfile
from pathlib import Path

import questionary
import typer

import kura.config

app = typer.Typer()

CONFIG = kura.config.load_config()
TEMPLATE_DIR = Path.home() / ".config/kura/templates"

if kura.config.CONFIG_FILE.exists():
    projects_dir = Path(CONFIG["projects_dir"])
else:
    projects_dir = Path.home() / "Kura Projects"


def load_templates():
    templates = {}

    for file in TEMPLATE_DIR.glob("*.py"):
        spec = importlib.util.spec_from_file_location(file.stem, file)

        if spec is None or spec.loader is None:
            continue

        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        if hasattr(module, "NAME") and hasattr(module, "setup"):
            templates[module.NAME] = module

    return templates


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
def new(name: str | None = None):
    if not projects_dir.exists():
        typer.echo("Kura hasn't been setup. Run 'kura setup'.", err=True)
        raise typer.Exit(code=1)

    placeholder = name or typer.prompt("Project Name")
    current_project_dir = projects_dir / placeholder

    if current_project_dir.exists():
        typer.echo(f"Project '{placeholder}' already exists.", err=True)
        raise typer.Exit(code=1)

    desc = typer.prompt("Short Description")

    templates = load_templates()

    if not templates:
        typer.echo("No templates found.", err=True)
        raise typer.Exit(code=1)

    template_name = questionary.select(
        "Select a template:",
        choices=list(templates.keys()),
        pointer=">",
        instruction="(Use arrow keys)",
    ).ask()

    if template_name is None:
        raise typer.Exit(code=1)

    template = templates[template_name]
    git = typer.confirm("Add git?")

    temp_dir = Path(tempfile.mkdtemp(prefix="kura-"))

    try:
        scripts = template.setup(placeholder, temp_dir)

        if git:
            import subprocess

            subprocess.run(["git", "init"], cwd=temp_dir, check=True)

        template_content = (
            TEMPLATE_DIR / "template.toml"
        ).read_text()

        content = template_content.format(
            name=placeholder,
            description=desc,
            scripts_template=scripts,
            git="true" if git else "false",
        )

        (temp_dir / "kura.toml").write_text(content)

        shutil.move(str(temp_dir), str(current_project_dir))

        typer.echo(f"Created project '{placeholder}'.")

    except Exception as e:
        typer.echo(f"Project creation failed: {e}", err=True)
        raise typer.Exit(code=1)

    finally:
        if temp_dir.exists():
            shutil.rmtree(temp_dir)