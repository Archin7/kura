import importlib.util
import shutil
import tempfile
from pathlib import Path

import questionary
import typer

import kura.config as conf

app = typer.Typer()

CONFIG = conf.load_config()
TEMPLATE_DIR = Path.home() / ".config/kura/templates"

if conf.CONFIG_FILE.exists():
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
def new():
    if not projects_dir.exists():
        typer.echo("Kura hasn't been setup. Run 'kura setup'.", err=True)
        raise typer.Exit(code=1)

    name = typer.prompt("Project Name")
    current_project_dir = projects_dir / name

    if current_project_dir.exists():
        typer.echo(f"Project '{name}' already exists.", err=True)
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
    project_created = False

    try:
        scripts = template.setup(name, temp_dir)

        if git:
            import subprocess

            subprocess.run(
                ["git", "init"],
                cwd=temp_dir,
                check=True,
                capture_output=True,
            )

        template_content = (TEMPLATE_DIR / "template.toml").read_text()

        content = template_content.format(
            name=name,
            description=desc,
            scripts_template=scripts,
            git="true" if git else "false",
        )

        (temp_dir / "kura.toml").write_text(content)

        shutil.move(str(temp_dir), str(current_project_dir))
        project_created = True

        conf.register_project(name, current_project_dir)

        typer.echo(f"Created project '{name}'.")

    except Exception as e:
        typer.echo(f"Project creation failed: {e}", err=True)

        # Rollback
        if project_created and current_project_dir.exists():
            shutil.rmtree(current_project_dir)

        if temp_dir.exists():
            shutil.rmtree(temp_dir)

        raise typer.Exit(code=1) from e