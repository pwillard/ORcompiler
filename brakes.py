from pathlib import Path
import yaml
import hashlib


def file_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def generate_brake_include(profile_name):

    profile_path = Path("profiles/brakes") / f"{profile_name}.yaml"
    profile_text = profile_path.read_text()

    new_hash = file_hash(profile_text)

    out_dir = Path("GENERATED/brakes")
    out_dir.mkdir(parents=True, exist_ok=True)

    inc_file = out_dir / f"{profile_name}.inc"
    hash_file = out_dir / f"{profile_name}.hash"

    # ---- cache check ----
    if inc_file.exists() and hash_file.exists():
        old_hash = hash_file.read_text()
        if old_hash == new_hash:
            print(f"[CACHE] brake profile unchanged: {profile_name}")
            return inc_file

    print(f"[BUILD] generating brake profile: {profile_name}")

    data = yaml.safe_load(profile_text)

    lines = []
    lines.append(
        f"comment ( Auto-generated brake profile: {profile_name} )"
    )

    for key, value in data["brake"].items():
        lines.append(f"{key} ( {value} )")

    lines.append("ORTSBrakeShoeFriction (")

    for entry in data["shoe_friction"]:
        lines.append(
            f"    Friction ( {entry['speed']} {entry['coefficient']} )"
        )

    lines.append(")")

    inc_file.write_text("\n".join(lines), encoding="utf-8")
    hash_file.write_text(new_hash)

    return inc_file