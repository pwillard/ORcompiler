# System Profile settings
# Used to define Coupler system and braking systems
# Needs much 'fleshing out' of variants, as you can see

SYSTEM_PROFILES = {

    "coupler": {
        "AAR_TYPE_E": "{COMMON}/INCLUDE/AAR_Type-E.inc",
        "AAR_TYPE_F": "{COMMON}/INCLUDE/AAR_Type-F.inc",
    },

    "brakes": {
        "FREIGHT": "{COMMON}/INCLUDE/freight_AirBrake.inc",
        "PASSENGER":   "{COMMON}/INCLUDE/passenger_Brake.inc",
    }
}


def resolve_system(system_type, name, creator_root):
    table = SYSTEM_PROFILES.get(system_type)
    if not table:
        raise ValueError(f"Unknown system type: {system_type}")

    key = str(name).strip().upper()

    if key not in table:
        raise ValueError(f"Unknown {system_type}: {key}")

    return table[key].replace("{COMMON}", creator_root)