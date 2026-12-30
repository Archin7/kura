import shlex
import subprocess
import tomllib
from pathlib import Path

import typer

app = typer.Typer()

try:
    kura_toml = Path() / "kura.toml"
except:
    typer.echo("Configuration file 'kura.toml' not found in current directory", err=True)
    raise typer.Exit(code=1)

def run_script(command: str, args: list[str] | None):
    command_args = shlex.split(command)

    if "<args>" in command_args:
        command_args.remove("<args>")
        command_args.extend(args or [])

    subprocess.run(command_args, check=True)

@app.command(context_settings={"allow_extra_args": True, "ignore_unknown_options": True})
def run(script: str, ctx: typer.Context):
    with kura_toml.open("rb") as f:
        toml = tomllib.load(f)

    try:
        to_run = toml["scripts"][script]
        
        run_script(to_run, ctx)
        
    except Exception:  # noqa: BLE001
        typer.echo(f"Script '{script}' not found in configuration")