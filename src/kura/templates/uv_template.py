import subprocess

NAME = "Python (uv)"

def setup(name: str, setup_dir) -> str:
    subprocess.run(
        ["uv", "init", "--name", name, "--python", "3.13"],
        cwd=setup_dir,
        check=True,
    )
    return f"""
run = "uv run python src/{name}/main.py <args>"
build = "uv build"
install = 'uv add <args>'"""

