# /// script
# dependencies = ["Pillow==13.0.0"]
# ///
"""Reproduce the lossless delivery image; keep the source PNG untouched."""
import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--check", action="store_true")
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
source = root / "assets/spicy-miso-limited.png"
target = root / "assets/spicy-miso-limited.webp"
with Image.open(source) as original:
    original.load()
    if original.mode not in ("RGB", "RGBA"):
        raise ValueError("Review a changed source pixel mode before conversion")
    encoded = io.BytesIO()
    options = {"lossless": True, "method": 6, "exact": True}
    if original.info.get("icc_profile"):
        options["icc_profile"] = original.info["icc_profile"]
    original.save(encoded, format="WEBP", **options)
    data = encoded.getvalue()
    with Image.open(io.BytesIO(data)) as decoded:
        assert decoded.size == original.size, "Dimensions changed"
        assert decoded.convert("RGBA").tobytes() == original.convert("RGBA").tobytes(), "Pixels changed"
        assert decoded.info.get("icc_profile") == original.info.get("icc_profile"), "ICC changed"
    if args.check:
        assert target.read_bytes() == data, "Regenerate the lossless WebP from its PNG source"
    else:
        target.write_bytes(data)
    print(json.dumps({"source_bytes": source.stat().st_size, "webp_bytes": len(data),
                      "size": original.size, "rgba_equal": True, "icc_equal": True,
                      "sha256": hashlib.sha256(data).hexdigest(), "check": args.check}))
