import shutil
import tomllib
from pathlib import Path

import tomlkit  # TODO: Migrade tomllib to tomlkit later for consistency
from platformdirs import user_config_dir

CONFIG_DIR = Path(user_config_dir("kura"))
CONFIG_FILE = CONFIG_DIR / "config.toml"

TEMPLATES_DIR = CONFIG_DIR / "templates"
SOURCE_TEMPLATES_DIR = Path(__file__).parent / "templates"


def save_config(projects_dir: Path):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    CONFIG_FILE.write_text(
        f'projects_dir = "{projects_dir}"\n',
        encoding="utf-8",
    )

    shutil.copytree(
        SOURCE_TEMPLATES_DIR,
        TEMPLATES_DIR,
        dirs_exist_ok=True,
    )

def register_project(name: str, path: Path):
    parsed = tomlkit.parse(CONFIG_FILE.read_text())
    
    if "projects" not in parsed:
        parsed["projects"] = tomlkit.table()
    
    parsed["projects"][name] = str(path)
       
    CONFIG_FILE.write_text(tomlkit.dumps(parsed))

def load_config() -> dict:
    if not CONFIG_FILE.exists():
        return {}

    with CONFIG_FILE.open("rb") as file:
        return tomllib.load(file)