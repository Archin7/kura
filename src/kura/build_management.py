import shlex
import subprocess
import tomllib
from pathlib import Path

import typer

app = typer.Typer()


def run_script(command: str, args: list[str] | None = None):
    command_args = shlex.split(command)

    if "<args>" in command_args:
        command_args.remove("<args>")
        command_args.extend(args or [])

    subprocess.run(command_args, check=True)


@app.command(context_settings={"allow_extra_args": True, "ignore_unknown_options": True})
def run(script: str, ctx: typer.Context):
    kura_toml = Path.cwd() / "kura.toml"

    if not kura_toml.is_file():
        typer.echo("Configuration file 'kura.toml' not found in current directory", err=True)
        raise typer.Exit(code=1)

    with kura_toml.open("rb") as f:
        toml = tomllib.load(f)

    if script not in toml.get("scripts", {}):
        typer.echo(f"Script '{script}' not found in configuration", err=True)
        raise typer.Exit(code=1)

    run_script(toml["scripts"][script], ctx.args)