import sys
import json
import platform
import importlib.metadata
from pathlib import Path
from datetime import datetime, timezone

packages = [
    "openai",
    "inspect-ai",
    "numpy",
    "pandas",
    "scipy",
    "matplotlib",
    "pytest"
]

info = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "python": sys.version,
    "platform": platform.system(),
    "architecture": platform.machine(),
    "dependencies": {
        package: importlib.metadata.version(package)
        for package in packages
    }
}

Path("results").mkdir(exist_ok=True)

Path("results/environment.json").write_text(
    json.dumps(info, indent=2)
)

print(json.dumps(info, indent=2))
print("\nEnvironment metadata saved.")
