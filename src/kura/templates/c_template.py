import shutil
from pathlib import Path

NAME = "C (CMake)"


def setup(name: str, setup_dir: Path) -> str:
    template_dir = Path(__file__).parent / "c"

    shutil.copytree(
        template_dir,
        setup_dir,
        dirs_exist_ok=True,
    )

    return f"""configure = "cmake -S . -B build"
build = "cmake --build build"
run = "./build/{name}"
clean = "cmake --build build --target clean"
rebuild = "cmake --build build --clean-first"
"""