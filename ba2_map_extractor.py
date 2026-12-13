"""
Pure standard-library Fallout 4 BA2 map extractor (read-only).

Detects a legitimately installed local PC copy of Fallout 4 (via Windows
Registry or standard Steam/GOG paths), locates `Textures\\Interface\\Pip-Boy\\WorldMap_d.DDS`
inside `Data\\Fallout4 - Textures*.ba2`, decodes the DXGI_FORMAT_BC1_UNORM (DXT1)
2048x2048 height/map texture cleanly into an 8-bit indexed Pip-Boy phosphor PNG,
and caches it locally in DATA_DIR (never bundled into distributable packages).
"""
import os
import struct
import zlib
from pathlib import Path

TARGET_TEXTURE = "textures\\interface\\pip-boy\\worldmap_d.dds"
TARGET_FARHARBOR_TEXTURE = "textures\\dlc03\\interface\\map\\mapfarharbor.dds"
TARGET_NUKAWORLD_TEXTURE = "textures\\dlc04\\interface\\map\\nukaworldmap.dds"


def find_fallout4_data_dir() -> Path | None:
    """Locate local Fallout 4 Data/ directory if installed on this Windows PC."""
    candidates: list[Path] = []
    if os.name == "nt":
        try:
            import winreg
            for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
                for sub in (
                    r"SOFTWARE\Bethesda Softworks\Fallout4",
                    r"SOFTWARE\WOW6432Node\Bethesda Softworks\Fallout4",
                ):
                    try:
                        with winreg.OpenKey(hive, sub) as k:
                            val, _ = winreg.QueryValueEx(k, "Installed Path")
                            if val:
                                candidates.append(Path(val))
                    except OSError:
                        pass
        except ImportError:
            pass

    for drive in ("C", "D", "E", "F"):
        candidates.extend([
            Path(f"{drive}:\\Program Files (x86)\\Steam\\steamapps\\common\\Fallout 4"),
            Path(f"{drive}:\\SteamLibrary\\steamapps\\common\\Fallout 4"),
            Path(f"{drive}:\\Games\\Fallout 4"),
            Path(f"{drive}:\\GOG Games\\Fallout 4"),
            Path(f"{drive}:\\XboxGames\\Fallout 4\\Content"),
        ])

    seen = set()
    for base in candidates:
        data_dir = base / "Data"
        key = str(data_dir).lower()
        if key in seen:
            continue
        seen.add(key)
        if (data_dir / "Fallout4 - Textures6.ba2").exists() or any(data_dir.glob("Fallout4 - Textures*.ba2")):
            return data_dir
    return None


def _read_ba2_bc1_chunk(
    data_dir: Path,
    glob_pattern: str,
    target_texture: str,
    priority_substr: str = "",
) -> tuple[int, int, bytes] | None:
    """Scan matching BA2 DX10 archives for `target_texture` (chunk 0 BC1)."""
    ba2_files = sorted(
        data_dir.glob(glob_pattern),
        key=lambda p: (0 if priority_substr and priority_substr in p.name else 1, p.name),
    )
    target_lower = target_texture.lower()
    for ba2_path in ba2_files:
        try:
            with ba2_path.open("rb") as f:
                hdr = f.read(24)
                if len(hdr) < 24:
                    continue
                magic, _ver, typ, count, name_off = struct.unpack("<4sI4sIQ", hdr)
                if magic != b"BTDX" or typ != b"DX10" or name_off == 0:
                    continue
                f.seek(name_off)
                target_idx = None
                for i in range(count):
                    raw_ln = f.read(2)
                    if len(raw_ln) < 2:
                        break
                    (ln,) = struct.unpack("<H", raw_ln)
                    name = f.read(ln).decode("utf-8", "replace").replace("/", "\\").lower()
                    if name == target_lower:
                        target_idx = i
                        break
                if target_idx is None:
                    continue

                f.seek(24)
                for i in range(count):
                    entry_hdr = f.read(24)
                    if len(entry_hdr) < 24:
                        break
                    _h, _ext, _dh, _u, nchunks, _csz, h, w, _mips, dxgi_fmt, _cube = struct.unpack("<I4sIBBHHHBBH", entry_hdr)
                    chunks = [struct.unpack("<QIIHHI", f.read(24)) for _ in range(nchunks)]
                    if i == target_idx:
                        if dxgi_fmt not in (71, 77) or not chunks or w == 0 or h == 0:
                            return None
                        off, packed_sz, unpacked_sz, _s_mip, _e_mip, _align = chunks[0]
                        f.seek(off)
                        raw_blob = f.read(packed_sz if packed_sz else unpacked_sz)
                        raw_tex = zlib.decompress(raw_blob) if packed_sz else raw_blob
                        if dxgi_fmt == 77:
                            # BC3/DXT5: 16 bytes per 4x4 block (8B alpha + 8B BC1 color)
                            nblocks = (w // 4) * (h // 4)
                            if len(raw_tex) < nblocks * 16:
                                return None
                            raw_tex = b"".join(raw_tex[b * 16 + 8 : b * 16 + 16] for b in range(nblocks))
                        return w, h, raw_tex
        except OSError:
            continue
    return None


def _decode_bc1_luma_to_indexed_png(width: int, height: int, raw_bc1: bytes) -> bytes:
    """Decode BC1/DXT1 monochrome blocks to an 8-bit Pip-Boy phosphor palette PNG."""
    bw = width // 4
    bh = height // 4
    # Precompute 6-bit green (0..63) -> 8-bit luma (0..255)
    g6_to_8 = [(i * 255) // 63 for i in range(64)]

    # Build 256-entry green phosphor palette matching Fallout's map brightness curve
    plte = bytearray()
    for luma in range(256):
        g = min(255, int(round(luma * 2.15)))
        r = min(255, int(round(g * 0.08)))
        b = min(255, int(round(g * 0.12)))
        plte.extend((r, g, b))

    # Output image buffer with leading PNG filter-type=0 byte per scanline
    stride = width + 1
    out = bytearray(height * stride)
    unpack_blk = struct.iter_unpack("<HHI", raw_bc1[: bw * bh * 8])

    # Pre-build 2-bit-code tuple decoders? Faster to slice directly by row-of-4-pixels
    # Row offset table for each of the 4 rows inside a 4x4 block
    for by in range(bh):
        row0 = (by * 4) * stride + 1
        row1 = row0 + stride
        row2 = row1 + stride
        row3 = row2 + stride
        for bx in range(bw):
            c0, c1, idx = next(unpack_blk)
            l0 = g6_to_8[(c0 >> 5) & 63]
            l1 = g6_to_8[(c1 >> 5) & 63]
            if c0 > c1:
                lut = (l0, l1, (2 * l0 + l1) // 3, (l0 + 2 * l1) // 3)
            else:
                lut = (l0, l1, (l0 + l1) // 2, 0)
            col = bx * 4
            # Unroll 4 rows cleanly in local variables for speed
            p0 = row0 + col
            out[p0]     = lut[idx & 3]
            out[p0 + 1] = lut[(idx >> 2) & 3]
            out[p0 + 2] = lut[(idx >> 4) & 3]
            out[p0 + 3] = lut[(idx >> 6) & 3]
            p1 = row1 + col
            out[p1]     = lut[(idx >> 8) & 3]
            out[p1 + 1] = lut[(idx >> 10) & 3]
            out[p1 + 2] = lut[(idx >> 12) & 3]
            out[p1 + 3] = lut[(idx >> 14) & 3]
            p2 = row2 + col
            out[p2]     = lut[(idx >> 16) & 3]
            out[p2 + 1] = lut[(idx >> 18) & 3]
            out[p2 + 2] = lut[(idx >> 20) & 3]
            out[p2 + 3] = lut[(idx >> 22) & 3]
            p3 = row3 + col
            out[p3]     = lut[(idx >> 24) & 3]
            out[p3 + 1] = lut[(idx >> 26) & 3]
            out[p3 + 2] = lut[(idx >> 28) & 3]
            out[p3 + 3] = lut[(idx >> 30) & 3]

    def png_chunk(tag: bytes, payload: bytes) -> bytes:
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 3, 0, 0, 0)  # 8-bit indexed palette
    idat = zlib.compress(out, level=6)
    return b"".join([
        b"\x89PNG\r\n\x1a\n",
        png_chunk(b"IHDR", ihdr),
        png_chunk(b"PLTE", bytes(plte)),
        png_chunk(b"IDAT", idat),
        png_chunk(b"IEND", b""),
    ])


def _extract_ba2_worldmap_png(
    dest_path: Path,
    glob_pattern: str,
    target_texture: str,
    priority_substr: str = "",
) -> bool:
    """Extract a BC1 world map DDS from local BA2 archives to an 8-bit green phosphor PNG."""
    if dest_path.exists() and dest_path.stat().st_size > 100_000:
        return True
    data_dir = find_fallout4_data_dir()
    if not data_dir:
        return False
    res = _read_ba2_bc1_chunk(data_dir, glob_pattern, target_texture, priority_substr)
    if not res:
        return False
    w, h, raw_bc1 = res
    if len(raw_bc1) < (w // 4) * (h // 4) * 8:
        return False
    png_bytes = _decode_bc1_luma_to_indexed_png(w, h, raw_bc1)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = dest_path.with_suffix(".tmp.png")
    tmp_path.write_bytes(png_bytes)
    tmp_path.replace(dest_path)
    return True


def extract_local_worldmap_png(dest_path: Path) -> bool:
    """
    Extract WorldMap_d.DDS from a locally installed PC copy of Fallout 4 and write
    an 8-bit green phosphor PNG to `dest_path`. Returns True on success.
    """
    return _extract_ba2_worldmap_png(dest_path, "Fallout4 - Textures*.ba2", TARGET_TEXTURE, "Textures6")


def extract_farharbor_worldmap_png(dest_path: Path) -> bool:
    """
    Extract MapFarHarbor.DDS from a locally installed Far Harbor DLC (DLCCoast)
    and write an 8-bit green phosphor PNG to `dest_path`. Returns True on success.
    """
    return _extract_ba2_worldmap_png(dest_path, "DLCCoast - Textures*.ba2", TARGET_FARHARBOR_TEXTURE)


def extract_nukaworld_worldmap_png(dest_path: Path) -> bool:
    """
    Extract NukaWorldMap.DDS from a locally installed Nuka-World DLC (DLCNukaWorld)
    and write an 8-bit green phosphor PNG to `dest_path`. Returns True on success.
    """
    return _extract_ba2_worldmap_png(dest_path, "DLCNukaWorld - Textures*.ba2", TARGET_NUKAWORLD_TEXTURE)


if __name__ == "__main__":
    import time
    t0 = time.perf_counter()
    test_out = Path(r"C:\Users\joaci\.gemini\antigravity\brain\da92eaa1-cbd3-4e68-a5b9-5ab3bf1eb5f1\scratch\test_extracted_worldmap.png")
    test_out.unlink(missing_ok=True)
    ok = extract_local_worldmap_png(test_out)
    dt = time.perf_counter() - t0
    print(f"EXTRACTED={ok} elapsed={dt:.2f}s size={test_out.stat().st_size if ok else 0}")
