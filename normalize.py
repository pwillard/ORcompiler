# Normalize.py

# ------------------------------------------------------------
# UNIT POLICY
# ------------------------------------------------------------
# All internal mass values are METRIC TONNES.
# YAML inputs may be pounds.
# Conversion happens ONLY during normalization.

# normalize_config() guarantees all downstream keys exist.
# build_variant must NEVER read raw YAML fields directly.


from units import pounds_to_tonnes


# ------------------------------------------------------------
# Shape Normalization
# ------------------------------------------------------------

def normalize_shape(cfg, diag=None):

    shape = cfg.get("shape")

    if shape is None:
        raise ValueError("shape is required")

    # legacy string form
    if isinstance(shape, str):
        cfg["shape"] = {"body": shape}
        if diag:
            diag.ok(f"shape detected: {shape}")
        return cfg

    # dictionary form
    if isinstance(shape, dict):

        detected = (
            shape.get("body")
            or shape.get("empty")
            or shape.get("loaded")
        )

        if not detected:
            raise ValueError(
                "shape dict must contain body, empty, or loaded"
            )

        if diag:
            diag.ok(f"shape detected: {detected}")

        return cfg

    raise ValueError("shape must be string or dict")


# ------------------------------------------------------------
# Mass Normalization
# ------------------------------------------------------------

def normalize_mass(cfg, diag=None):

    # already normalized
    if "mass_tonnes" in cfg:
        return cfg

    empty_mass = cfg.get("empty_mass")

    if empty_mass is None:
        raise ValueError("empty_mass is required")

    cfg["mass_tonnes"] = pounds_to_tonnes(str(empty_mass))

    if diag:
        diag.ok(
            f"normalized empty_mass → mass_tonnes = "
            f"{cfg['mass_tonnes']:.2f}"
        )

    return cfg


# ------------------------------------------------------------
# Main Entry
# ------------------------------------------------------------

def normalize_config(cfg, diag=None):

    cfg = normalize_mass(cfg, diag)
    cfg = normalize_shape(cfg, diag)

    return cfg