#-------------------------------------------------------------------------------
# Name:        Wag_Builder
# Purpose: Programmatically build an Open Rails WAG file from a YAML definition
#
# Author:      willard
#
# Created:     24/02/2026
#-------------------------------------------------------------------------------

from pathlib import Path
import yaml,sys
from jinja2 import Environment,FileSystemLoader

from naming import build_base_name,build_variant_name,build_display_name
from units import pounds_to_tonnes
from physics import compute_davis,compute_derailment_inputs
from sound_profiles import resolve_sound,resolve_auto_sound
from asset_utils import copy_asset_once,copy_shape_textures
from systems_profiles import resolve_system
from include_utils import copy_include_if_needed
from resistance import compute_davis_from_prototype
from normalize import normalize_config
from diagnostics import Diagnostics
import traceback
from shape_utils import resolve_body_shape
from validator import validate_config



DIAG = Diagnostics("--diagnostics" in sys.argv)

BASE=Path(__file__).parent
ASSETS_DIR=BASE/"assets"
COMMON_SRC = BASE / "assets" / "COMMON"
STAGED = set()


OUTPUT_DIR=Path(sys.argv[1]) if len(sys.argv)>1 else BASE/"output"
OUTPUT_DIR.mkdir(parents=True,exist_ok=True)

env = Environment(
    loader=FileSystemLoader(BASE / "templates"),
    trim_blocks=True,
    lstrip_blocks=True,
)

# ---- register custom filters BEFORE loading template ----
env.filters["basename"] = lambda p: Path(p).name

template = env.get_template("wagon.wag.j2")

#-----------------------------------------------------------------------------   
def stage_yaml_assets(cfg, wagon_dir):
    """
    Stage all shapes referenced in YAML and copy textures
    referenced inside those shapes.
    """

    shape_list = []

    # ---- BODY SHAPE ----
    shape_value = cfg.get("shape")

    if isinstance(shape_value, str):
        body = shape_value
    elif isinstance(shape_value, dict):
        # backward compatibility with old YAML
        body = shape_value.get("body")
    else:
        body = None


    if body:
        shape_list.append(body)

    # ---- LOAD SHAPES ----
    load = cfg.get("load", {})

    # ignore empty string safely
    empty_shape = load.get("empty")
    if isinstance(empty_shape, str) and empty_shape.strip():
        shape_list.append(empty_shape)

    loaded = load.get("loaded")
    if isinstance(loaded, dict):
        loaded_shape = loaded.get("shape")
        if loaded_shape:
            shape_list.append(loaded_shape)

    # remove duplicates while preserving order
    seen = set()
    shape_list = [s for s in shape_list if not (s in seen or seen.add(s))]

    # ---- COPY + TEXTURE SCAN ----
    for rel_path in shape_list:
        shape_src = copy_asset_once(rel_path, ASSETS_DIR, wagon_dir)
        copy_shape_textures(shape_src, ASSETS_DIR, wagon_dir)
#-----------------------------------------------------------------------------   
def init_template_defaults(data):
    """
    Ensure template variables always exist.
    Prevents Jinja UndefinedError crashes.
    """

    # -----------------------------
    # identity
    # -----------------------------
    data.setdefault("name", "UNKNOWN")
    data.setdefault("display_name", data["name"])

    # -----------------------------
    # geometry
    # -----------------------------
    data.setdefault("shape_file", "")

    # -----------------------------
    # mass
    # -----------------------------
    data.setdefault("mass_tonnes", 0.0)

    # -----------------------------
    # includes
    # -----------------------------
    data.setdefault("includes", [])

    # -----------------------------
    # load structure
    # -----------------------------
    data.setdefault("load", {})
    data["load"].setdefault("loaded", None)

    # -----------------------------
    # Open Rails physics defaults
    # -----------------------------
    data.setdefault("ORTSDavis_A", 0)
    data.setdefault("ORTSDavis_B", 0)
    data.setdefault("ORTSDavis_C", 0)
    data.setdefault("ORTSDavisDragConstant", 0)
    data.setdefault("ORTSStandstillFriction", 0)
    data.setdefault("ORTSMergeSpeed", 0)

    return data

#-------------------------------------------------------------------------------

def write_wag(data):
    wagon_dir=OUTPUT_DIR/data["base_name"]
    wagon_dir.mkdir(parents=True,exist_ok=True)
    data = init_template_defaults(data)
    out=template.render(**data)
    (wagon_dir/f"{data['name']}.wag").write_text(out,encoding="utf-16")
    print("Built:",data["name"])

#-------------------------------------------------------------------------------

def build_variant(cfg, variant, DIAG):

    # -------------------------------------------------
    # NAMING
    # -------------------------------------------------
    base_name = build_base_name(cfg)
    suffix = variant.get("suffix", "")

    DIAG.info(f"Building variant: {suffix or 'BASE'}")

    data = dict(cfg)
    data["base_name"] = base_name

    # -------------------------------------------------
    # MASS (normalized system)
    # -------------------------------------------------

    mass_tonnes = cfg["mass_tonnes"] 

    if suffix == "LD":
        load_cfg = cfg.get("load", {}).get("loaded")
        if load_cfg and "weight" in load_cfg:
            mass_tonnes += pounds_to_tonnes(load_cfg["weight"])


    # Make results available
    data["mass_tonnes"] = mass_tonnes

    # -------------------------------------------------
    # OUTPUT DIRECTORY
    # -------------------------------------------------
    wagon_dir = OUTPUT_DIR / base_name
    wagon_dir.mkdir(parents=True, exist_ok=True)

    # -------------------------------------------------
    # BODY SHAPE (normalized: shape is STRING now)
    # -------------------------------------------------
    #body_shape = cfg["shape"]
    body_shape = resolve_body_shape(cfg, suffix)

    shape_cfg = cfg["shape"]

    suffix = variant.get("suffix", "")

    if suffix == "LD":
        body_shape = shape_cfg.get("loaded") or shape_cfg.get("body")
    else:
        body_shape = shape_cfg.get("empty") or shape_cfg.get("body")

    if not body_shape:
        raise ValueError("No body shape defined")


    shape_src = copy_asset_once(
        body_shape,
        ASSETS_DIR,
        wagon_dir,
    )

    copy_shape_textures(
        shape_src,
        ASSETS_DIR,
        wagon_dir,
    )

    # template still expects nested structure
    data.setdefault("shape", {})
    #data["shape"]["body"] = shape_src.name
    data["shape_file"] = shape_src.name

    # -------------------------------------------------
    # VARIANT NAMING
    # -------------------------------------------------
    data["name"] = build_variant_name(base_name, suffix)
    data["display_name"] = build_display_name(cfg, suffix)

    # -------------------------------------------------
    # FREIGHT ANIMS (template compatibility)
    # -------------------------------------------------
    load_cfg = cfg.get("load", {})
    freight_anims = {"static": [], "loaded": []}

    if isinstance(load_cfg.get("loaded"), dict):
        shp = load_cfg["loaded"].get("shape")
        if shp:
            shape_src = copy_asset_once(
                shp,
                ASSETS_DIR,
                wagon_dir,
            )

            copy_shape_textures(
                shape_src,
                ASSETS_DIR,
                wagon_dir,
            )

            freight_anims["loaded"].append({
                "shape": shape_src.name
            })

    data["freight_anims"] = freight_anims

    # -------------------------------------------------
    # SOUND PROFILE
    # -------------------------------------------------
    sound_profile = cfg.get("sound_profile")

    if not sound_profile:
        raise ValueError(
            f"{base_name}: sound_profile must be specified"
        )

    if sound_profile == "auto":
        sound_profile = resolve_auto_sound(cfg["type"])
        print(f"Auto sound selected: {sound_profile}")

        sound_include = resolve_sound(sound_profile, ASSETS_DIR)

    #data["includes"] = [sound_include]
    # -------------------------------------------------
    # Process Includes
    # -------------------------------------------------

    data["includes"] = []

    # system includes
    data["includes"].append({
        "type": "system",
        "path": "../RSS_COMMON/INCLUDE/AAR_Type-E.inc",
    })

    data["includes"].append({
        "type": "system",
        "path": "../RSS_COMMON/INCLUDE/freight_AirBrake.inc",
    })

    # sound include
    data["includes"].append({
        "type": "sound",
        "path": sound_include,
    })

    # -------------------------------------------------
    # Physics (PER VARIANT)
    # -------------------------------------------------
    physics_cfg = {
        "prototype": cfg.get("prototype", {}),
        "mass_tonnes": mass_tonnes,
        "type": cfg.get("type"),
        "dimensions": cfg.get("dimensions", {}),
    }

    davis = compute_davis_from_prototype(physics_cfg, DIAG)

    if davis:
        data.update(davis)

    # -------------------------------------------------
    # Derailment Geometry
    # -------------------------------------------------
    derailment = compute_derailment_inputs(cfg, DIAG)

    if derailment:
        data.update(derailment)

    # -------------------------------------------------
    # WRITE OUTPUT
    # -------------------------------------------------
    write_wag(data)
#-----------------------------------------------------------------------------    

def main():

    failures = 0

    for y in (BASE / "wagons").glob("*.yaml"):

        print("\nBuilding from:", y)

        try:
            cfg = yaml.safe_load(y.read_text())
            cfg["wagon_dir"] = y.parent
            #cfg = yaml.safe_load(open(path).read())
            #cfg = normalize_config(cfg)
            cfg = normalize_config(cfg, DIAG)

            validate_config(cfg, DIAG)


            for v in cfg.get("variants", [{}]):
                build_variant(cfg, v,DIAG)

            # Normalize schema
            cfg = normalize_config(cfg, DIAG)

             # Compute Davis resistance
            davis = compute_davis_from_prototype(cfg, DIAG)
            DIAG.info(f"type(prototype) = {type(cfg.get('prototype'))}")
            cfg.update(davis)


        except Exception as e:
            print("\nFULL TRACEBACK:")
            traceback.print_exc()



    if failures:
        print(f"\nBuild completed with {failures} error(s).")
        raise SystemExit(1)
    else:
        print("\nBuild completed successfully.")

#-----------------------------------------------------------------------------    

if __name__=="__main__":
    main()
