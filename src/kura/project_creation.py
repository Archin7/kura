import shutil
import subprocess
import tempfile
from pathlib import Path

import questionary
import typer

import kura.config

app = typer.Typer()

CONFIG = kura.config.load_config()
TEMPLATE_DIR = Path(__file__).parent / "templates"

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
def new(name: str | None = None):  # sourcery skip: raise-from-previous-error
    if not projects_dir.exists():
        typer.echo("Kura hasn't been initialized. Run 'kura setup'.", err=True)
        raise typer.Exit(code=1)

    placeholder = name or typer.prompt("Project Name")
    current_project_dir = projects_dir / placeholder

    if current_project_dir.exists():
        typer.echo(f"Project '{placeholder}' already exists.", err=True)
        raise typer.Exit(code=1)

    desc = typer.prompt("Short Description")

    template = questionary.select(
        "Select a template:",
        choices=["Python (uv)", "C (CMake)"],
        pointer=">",
        instruction="(Use arrow keys)",
    ).ask()

    if template is None:
        raise typer.Exit(code=1)

    git = typer.confirm("Add git?")

    temp_dir = Path(tempfile.mkdtemp(prefix="kura-"))

    try:
        match template:
            case "Python (uv)":
                subprocess.run(
                    ["uv", "init", "--name", placeholder, "--python", "3.13"],
                    cwd=temp_dir,
                    check=True,
                )
                build_template = TEMPLATE_DIR / "uv_template.toml"

            case "C (CMake)":
                c_temp = TEMPLATE_DIR / "c"
                shutil.copytree(c_temp, temp_dir, dirs_exist_ok=True)
                build_template = TEMPLATE_DIR / "c_template.toml"
                cmake_file = temp_dir / "CMakeLists.txt"

                cmake_content = cmake_file.read_text()
                cmake_content = cmake_content.replace("{name}", placeholder)
                cmake_file.write_text(cmake_content)

        if git:
            subprocess.run(["git", "init"], cwd=temp_dir, check=True)

        btemp_content = build_template.read_text().format(name=placeholder)
        
        template_content = (
            TEMPLATE_DIR / "template.toml"
        ).read_text()

        content = template_content.format(
            name=placeholder,
            description=desc,
            scripts_template=btemp_content,
            git="true" if git else "false",
        )

        (temp_dir / "kura.toml").write_text(content)

        # Move the completed project into its final location.
        shutil.move(str(temp_dir), str(current_project_dir))

        typer.echo(f"Created project '{placeholder}'.")

    except Exception as e:  # noqa: BLE001
        typer.echo(f"Project creation failed: {e}", err=True)
        raise typer.Exit(code=1)

    finally:
        if temp_dir.exists():
            shutil.rmtree(temp_dir)