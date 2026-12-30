"""One-time download or offline installation of the pinned MIT-licensed JSON header."""

import hashlib
import sys
from pathlib import Path
from urllib.request import urlopen

URL = "https://raw.githubusercontent.com/nlohmann/json/v3.12.0/single_include/nlohmann/json.hpp"
DIGEST = "aaf127c04cb31c406e5b04a63f1ae89369fccde6d8fa7cdda1ed4f32dfc5de63"
target = Path(__file__).resolve().parents[1] / "build/include/nlohmann/json.hpp"
if len(sys.argv) > 1:
    data = Path(sys.argv[1]).read_bytes()
elif target.exists():
    data = target.read_bytes()
else:
    with urlopen(URL, timeout=30) as stream:
        data = stream.read(2_000_000)
if hashlib.sha256(data).hexdigest() != DIGEST:
    sys.exit("Wrong json.hpp digest. Supply a clean v3.12.0 single header as the argument.")
if not target.exists() or target.read_bytes() != data:
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_bytes(data)
print("Verified nlohmann/json v3.12.0")
