from pathlib import Path


class ValidationError(Exception):
    pass


def validate_config(cfg, diag=None):

    errors = []
    warnings = []

    # -------------------------
    # Shape
    # -------------------------
    if "shape" not in cfg:
        errors.append("shape is required")

    # -------------------------
    # Prototype / Resistance
    # -------------------------
    proto = cfg.get("prototype")
    if not proto:
        errors.append("prototype block missing")
    else:
        res = proto.get("resistance")

        if not res:
            errors.append("prototype.resistance missing")
        else:
            method = str(res.get("method", "")).strip()

            if method == "coalstone_fcalc":
                if "frontal_area_ft2" not in res:
                    errors.append(
                        "coalstone_fcalc requires frontal_area_ft2"
                    )

    # -------------------------
    # Mass sanity
    # -------------------------
    mass = cfg.get("mass_tonnes")

    if mass:
        if mass < 5:
            warnings.append("mass unusually small (<5t)")
        if mass > 200:
            warnings.append("mass unusually large (>200t)")

    # -------------------------
    # Report
    # -------------------------
    for w in warnings:
        if diag:
            diag.info(f"WARNING: {w}")

    if errors:
        for e in errors:
            if diag:
                diag.info(f"ERROR: {e}")
        raise ValidationError("Configuration validation failed")