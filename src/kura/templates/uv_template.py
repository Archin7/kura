import subprocess
import tomllib
from pathlib import Path

NAME = "Python (uv)"


def setup(name: str, setup_dir: Path) -> str:
    subprocess.run(
        ["uv", "init", "--name", name, "--python", "3.13", "--vcs", "none"],
        cwd=setup_dir,
        check=True,
    )

    with (setup_dir / "pyproject.toml").open("rb") as file:
        package_name = tomllib.load(file)["project"]["name"]

    main_file = setup_dir / "src" / package_name / "main.py"
    main_file.parent.mkdir(parents=True, exist_ok=True)
    main_file.write_text(
        'def main() -> None:\n'
        '    print("Hello, World!")\n'
        '\n'
        '\n'
        'if __name__ == "__main__":\n'
        '    main()\n',
        encoding="utf-8",
    )

    return f"""
run = "uv run python src/{package_name}/main.py <args>"
build = "uv build"
install = 'uv add <args>'"""

