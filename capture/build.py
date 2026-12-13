"""Build the UI Automation helper with the compiler supplied by Windows."""

import os
from pathlib import Path
import subprocess

from capture import HELPER


def compile_cs(source: Path, output: Path, *references: str) -> None:
    framework = Path(os.environ["SystemRoot"]) / "Microsoft.NET/Framework64/v4.0.30319"
    output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            str(framework / "csc.exe"), "/nologo", "/platform:x64", "/optimize+",
            "/utf8output", "/out:" + str(output), "/lib:" + str(framework / "WPF"),
            *("/reference:" + name + ".dll" for name in references), str(source),
        ],
        check=True,
    )


if __name__ == "__main__":
    compile_cs(
        Path(__file__).with_name("Capture.cs"), HELPER,
        "UIAutomationClient", "UIAutomationTypes", "WindowsBase",
    )
