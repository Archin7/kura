import tomllib
from pathlib import Path

from platformdirs import user_config_dir

CONFIG_DIR = Path(user_config_dir("kura"))
CONFIG_FILE = CONFIG_DIR / "config.toml"

def save_config(projects_dir: Path):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    CONFIG_FILE.write_text(
        f'projects_dir = "{projects_dir}"\n',
        encoding="utf-8",
    )
    
def load_config() -> dict:
    if not CONFIG_FILE.exists():
        return {}

    with CONFIG_FILE.open("rb") as file:
        return tomllib.load(file)