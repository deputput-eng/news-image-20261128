"""make.fun bounty news-image-20261128: writes the pre-rendered news summary image.
Deterministic, no network. The grader runs this as an unprivileged user with the repo
read-only at /bot and a writable /output it does not own, so never chmod the directory:
write the bytes to a fresh file and only set that file's mode."""
import os
from pathlib import Path

src = Path(__file__).resolve().parent / "entry.png"
out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
out_dir.mkdir(parents=True, exist_ok=True)
dst = out_dir / "entry.png"
dst.write_bytes(src.read_bytes())
try:
    os.chmod(dst, 0o644)
except OSError:
    pass
