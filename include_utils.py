# Include_utils.py  
#
#

from pathlib import Path
import shutil


def copy_include_if_needed(include_path, common_src, output_root):
    """
    Copy INCLUDE file referenced by WAG into output tree.
    """

    # example include:
    # ../RSS_COMMON/INCLUDE/AAR_Type-E.inc

    parts = Path(include_path).parts

    try:
        idx = parts.index("RSS_COMMON")
    except ValueError:
        return  # not a managed include

    rel = Path(*parts[idx:])           # RSS_COMMON/INCLUDE/...
    src = common_src / rel.relative_to("RSS_COMMON")
    dest = output_root / rel

    if not src.exists():
        raise FileNotFoundError(f"Missing include source: {src}")

    dest.parent.mkdir(parents=True, exist_ok=True)

    if not dest.exists():
        shutil.copy2(src, dest)
        print("Copied include:", dest.name)