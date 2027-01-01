"""Check or regenerate the combined ChatGPT Project source from R01–R06."""

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "BH-Research-Knowledge.md"
VERSION = "1.1.0"
INTRO = f"""# BH Game Systems Research · Knowledge

**Boar’s Head Studio · v{VERSION}**

Use this single source with BH-Research-Instructions.txt or upload R01–R06 individually. Keep one set in the research Project. The full report stays with the researcher. Only the R06 file goes to the game’s Designer. The producer sends the intake message separately in chat.

| Reference | Task |
| --- | --- |
| R01 | Define the system, assumptions, scope and comparison set. |
| R02 | Compare marketplace assets and normalize features. |
| R03 | Investigate game behavior and weigh player evidence. |
| R04 | Produce complete research drafts and the approved research record. |
| R05 | Record the decision, check the export and display the chat message. |
| R06 | Produce the standalone Designer handoff after approval. |"""


def build() -> str:
    files = sorted((ROOT / "Knowledge").glob("R*.md"))
    if [p.name.split("-")[0] for p in files] != [f"R{i:02}" for i in range(1, 7)]:
        raise ValueError("expected one source each for R01 through R06")
    parts = [INTRO]
    for path in files:
        source = path.read_text(encoding="utf-8").rstrip()
        if not source.startswith("# " + path.name[:3] + " · ") or f"Research {VERSION}**" not in source:
            raise ValueError(f"check header and version in {path.name}")
        parts.append(source)
    return "\n\n---\n\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="replace the combined handbook")
    args = parser.parse_args()
    instructions = (ROOT / "BH-Research-Instructions.txt").read_text(encoding="utf-8")
    if VERSION not in instructions.splitlines()[0] or len(instructions) > 8000:
        raise SystemExit("check the Project instructions version and length")
    content = build()
    if args.write:
        TARGET.write_text(content, encoding="utf-8", newline="\n")
    if not TARGET.exists() or TARGET.read_text(encoding="utf-8") != content:
        raise SystemExit("handbook out of sync, review the sources and run with --write")
    print(f"Research {VERSION} - R01-R06 match the combined handbook. Instructions: {len(instructions)} characters.")


if __name__ == "__main__":
    main()
