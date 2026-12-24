"""Print test dependencies selected by the installed Home Assistant release."""
import json
from pathlib import Path

import homeassistant

root = Path(__file__).resolve().parents[1]
core = Path(homeassistant.__file__).parent
print(f"-c {core / 'package_constraints.txt'}")
for domain in ("stream", "camera", "ffmpeg"):
    manifest = json.loads((core / "components" / domain / "manifest.json").read_text())
    for requirement in manifest.get("requirements", []):
        print(requirement)
for requirement in json.loads((root / "custom_components/local_babyphone/manifest.json").read_text())["requirements"]:
    print(requirement)
