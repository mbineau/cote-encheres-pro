"""Cross-browser packager & icon builder for Encheres Auto Pro (Firefox + Chrome MV3)."""

from __future__ import annotations

import json
import struct
import zipfile
import zlib
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parent
SCRATCH = ROOT.parent
DIST_DIR = ROOT / "dist"

EXTENSIONS = [
    {
        "slug": "alcopa-cote",
        "source_dir": SCRATCH / "alcopa-cote-firefox",
        "primary": (2, 104, 181),    # #0268B5
        "secondary": (10, 61, 115),   # #0A3D73
        "accent": (16, 185, 129),     # #10B981
    },
    {
        "slug": "interencheres-cote",
        "source_dir": SCRATCH / "interencheres-cote-firefox",
        "primary": (200, 16, 46),     # #C8102E
        "secondary": (138, 11, 32),   # #8A0B20
        "accent": (245, 158, 11),     # #F59E0B
    },
]

# 5x7 crisp bitmap for Euro symbol (€)
EURO_GLYPH = [
    " 111 ",
    "1   1",
    "1111 ",
    "1    ",
    "1111 ",
    "1   1",
    " 111 ",
]


def _png_chunk(tag: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(tag + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)


def _write_png(path: Path, size: int, primary: tuple[int, int, int], secondary: tuple[int, int, int], accent: tuple[int, int, int]) -> None:
    """Render a crisp anti-aliased rounded-square icon with Euro badge in pure Python."""
    rows = []
    radius = size * 0.22
    cx = (size - 1) / 2.0
    cy = (size - 1) / 2.0

    # Glyph bounding box (centered slightly left/middle)
    gw, gh = 5, 7
    scale = max(1, int(size * 0.085))
    gx0 = int((size - gw * scale) / 2)
    gy0 = int((size - gh * scale) / 2)

    for y in range(size):
        row = bytearray([0])  # filter type 0
        t = y / max(1, size - 1)
        bg_r = int(primary[0] * (1 - t) + secondary[0] * t)
        bg_g = int(primary[1] * (1 - t) + secondary[1] * t)
        bg_b = int(primary[2] * (1 - t) + secondary[2] * t)

        for x in range(size):
            # Signed distance to rounded box
            dx = max(0.0, abs(x - cx) - (size / 2.0 - radius))
            dy = max(0.0, abs(y - cy) - (size / 2.0 - radius))
            dist = (dx * dx + dy * dy) ** 0.5 - radius
            alpha = max(0, min(255, int(255 * (0.5 - dist))))
            if alpha <= 0:
                row.extend((0, 0, 0, 0))
                continue

            r, g, b = bg_r, bg_g, bg_b

            # Subtle accent corner dot top-right for 48/128px
            if size >= 32:
                adx = x - (size * 0.78)
                ady = y - (size * 0.22)
                if adx * adx + ady * ady <= (size * 0.09) ** 2:
                    r, g, b = accent

            # Euro glyph overlay
            gx = (x - gx0) // scale
            gy = (y - gy0) // scale
            if 0 <= gx < gw and 0 <= gy < gh and gx0 <= x < gx0 + gw * scale and gy0 <= y < gy0 + gh * scale:
                if EURO_GLYPH[gy][gx] == "1":
                    r, g, b = (255, 255, 255)

            row.extend((r, g, b, alpha))
        rows.append(bytes(row))

    raw = b"".join(rows)
    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    png_bytes = (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", zlib.compress(raw, 9))
        + _png_chunk(b"IEND", b"")
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png_bytes)


def _iter_extension_files(src_dir: Path) -> Iterable[Path]:
    for p in sorted(src_dir.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(src_dir)
        parts = rel.parts
        if parts[0] in ("tests", ".git", "__pycache__"):
            continue
        if p.name in ("package.json", "package-lock.json", "README.md") or p.suffix == ".zip":
            continue
        yield p


def _validate_zip(zip_path: Path, browser: str) -> None:
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = set(zf.namelist())
        assert "manifest.json" in names, f"{zip_path.name}: missing manifest.json"
        manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
        assert len(manifest.get("name", "")) <= 45, f"{zip_path.name}: manifest name exceeds 45 chars"
        assert len(manifest.get("description", "")) <= 132, f"{zip_path.name}: manifest description exceeds 132 chars"

        if browser == "chrome":
            assert "browser_specific_settings" not in manifest, f"{zip_path.name}: chrome must omit gecko settings"
            sw = (manifest.get("background") or {}).get("service_worker")
            assert sw and sw in names, f"{zip_path.name}: missing Chrome service_worker {sw}"
        else:
            gecko = (manifest.get("browser_specific_settings") or {}).get("gecko") or {}
            assert gecko.get("id"), f"{zip_path.name}: missing gecko id"
            assert (gecko.get("data_collection_permissions") or {}).get("required"), (
                f"{zip_path.name}: missing gecko.data_collection_permissions.required"
            )
            for sc in (manifest.get("background") or {}).get("scripts") or []:
                assert sc in names, f"{zip_path.name}: missing background script {sc}"

        for cs in manifest.get("content_scripts") or []:
            for js in cs.get("js") or []:
                assert js in names, f"{zip_path.name}: missing content script {js}"

        popup = (manifest.get("action") or {}).get("default_popup")
        if popup:
            assert popup in names, f"{zip_path.name}: missing popup {popup}"

        for _, icon_path in (manifest.get("icons") or {}).items():
            assert icon_path in names, f"{zip_path.name}: missing icon {icon_path}"

        for n in names:
            assert not n.startswith("tests/"), f"{zip_path.name}: tests/ leaked into ZIP"


def build_all() -> list[dict[str, str]]:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    built: list[dict[str, str]] = []

    for ext in EXTENSIONS:
        src_dir = ext["source_dir"]
        icons_dir = src_dir / "icons"
        for sz in (16, 48, 128):
            _write_png(icons_dir / f"icon-{sz}.png", sz, ext["primary"], ext["secondary"], ext["accent"])

        manifest = json.loads((src_dir / "manifest.json").read_text(encoding="utf-8"))
        version = manifest["version"]

        for browser in ("firefox", "chrome"):
            out_zip = DIST_DIR / f"{ext['slug']}-{browser}-v{version}.zip"
            manifest_copy = json.loads(json.dumps(manifest))
            if browser == "chrome":
                manifest_copy.pop("browser_specific_settings", None)
                manifest_copy["background"] = {"service_worker": "src/background/sw.js"}

            with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for fpath in _iter_extension_files(src_dir):
                    rel_posix = fpath.relative_to(src_dir).as_posix()
                    if rel_posix == "manifest.json":
                        zf.writestr("manifest.json", json.dumps(manifest_copy, indent=2, ensure_ascii=False))
                    elif browser == "firefox" and rel_posix == "src/background/sw.js":
                        continue
                    else:
                        zf.write(fpath, rel_posix)

            _validate_zip(out_zip, browser)
            built.append({
                "extension": ext["slug"],
                "browser": browser,
                "version": version,
                "zip_path": str(out_zip),
                "size_kb": f"{out_zip.stat().st_size / 1024:.1f}",
            })

    return built


if __name__ == "__main__":
    results = build_all()
    for r in results:
        print(f"OK [{r['browser']:7s}] {r['extension']} v{r['version']} -> {r['zip_path']} ({r['size_kb']} KB)")
