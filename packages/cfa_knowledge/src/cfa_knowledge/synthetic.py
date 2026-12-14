"""Load a bundled synthetic fixture, not an official curriculum snapshot."""
import json
from importlib.resources import files


def load_demo() -> dict[str, object]:
    """Return a fresh JSON object from the installed distribution."""
    return json.loads(files("cfa_knowledge").joinpath("data/demo.json").read_text(encoding="utf-8"))
