"""
asset_utils.py

Handles staging of assets for the RSS OR WAG builder.

Responsibilities:
    - Copy shape (.S) files from assets/
    - Detect texture references inside MSTS/OpenRails .S files
    - Copy DDS (preferred) or ACE textures from assets/textures/
"""

from pathlib import Path
import shutil
import re


# ------------------------------------------------------------
# TEXTURE DETECTION
#
# We scan RAW BYTES because MSTS .S files are often UTF-16.
# Regex finds ANY filename ending in .dds or .ace.
# ------------------------------------------------------------

# Not working
#TEXTURE_PATTERN = re.compile(
#    rb'([A-Za-z0-9_\-./\\]+\.(?:dds|ace))',
#    re.IGNORECASE
#)


def find_textures_in_shape(shape_path):
    """
    Extract texture filenames from MSTS/OpenRails .S files.

    Handles:
        - UTF-16LE SIMISA shapes (normal MSTS format)
        - UTF-8 / ASCII exports
    """

    raw = shape_path.read_bytes()

    # ---- Try UTF-16LE first (standard MSTS encoding)
    try:
        text = raw.decode("utf-16le")
    except UnicodeDecodeError:
        # fallback for ASCII exports
        text = raw.decode("latin1", errors="ignore")

    matches = re.findall(
        r'([A-Za-z0-9_\-./\\]+\.(?:dds|ace))',
        text,
        re.IGNORECASE
    )

    textures = []

    for m in matches:
        textures.append(Path(m).name)

    # remove duplicates preserving order
    seen = set()
    textures = [t for t in textures if not (t in seen or seen.add(t))]

    return textures



# ------------------------------------------------------------
# SHAPE COPYING
# ------------------------------------------------------------

def copy_asset_once(asset_rel_path, assets_root: Path, dest_folder: Path):
    """
    Copy a shape file from assets/ into wagon output folder.
    Safe to call multiple times.
    """

    src = assets_root / asset_rel_path

    if not src.exists():
        raise FileNotFoundError(
            f"Missing asset: {asset_rel_path}\n"
            f"Expected at: {src}"
        )

    dest = dest_folder / src.name

    if not dest.exists():
        shutil.copy2(src, dest)
        print("Copied asset:", src.name)

    return src


# ------------------------------------------------------------
# TEXTURE COPYING
# ------------------------------------------------------------

def copy_shape_textures(shape_path: Path,
                        assets_root: Path,
                        dest_folder: Path):
    """
    Copy textures referenced by a shape.

    Rules:
        - Prefer DDS if present
        - Fall back to ACE
        - Only copy once
    """

    textures = find_textures_in_shape(shape_path)

    print("Scanning shape:", shape_path.name)
    print("Textures detected:", textures)

    tex_root = assets_root / "textures"

    for tex_name in textures:

        base = Path(tex_name).stem

        dds = tex_root / f"{base}.dds"
        ace = tex_root / f"{base}.ace"

        chosen = None

        if dds.exists():
            chosen = dds
        elif ace.exists():
            chosen = ace

        if not chosen:
            print(f"WARNING texture not found: {tex_name}")
            continue

        dest = dest_folder / chosen.name

        if not dest.exists():
            shutil.copy2(chosen, dest)
            print("Copied texture:", chosen.name)