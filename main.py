"""make.fun bounty news-image-20261128: writes the pre-rendered news summary image.
Deterministic, no network: copies entry.png from the repo to /output/entry.png."""
import os
import shutil
from pathlib import Path

src = Path(__file__).resolve().parent / "entry.png"
out_dir = Path("/output")
out_dir.mkdir(parents=True, exist_ok=True)
os.chmod(out_dir, 0o755)
dst = out_dir / "entry.png"
shutil.copyfile(src, dst)
os.chmod(dst, 0o644)
