# Sound Profiles
# relying on default sound definitions available globally


SOUND_PROFILES = {
    "freight_light":"genfreightwag1.sms",
    "freight_medium":"genfreightwag2.sms",
    "freight_heavy":"genfreightwag4.sms",
    "passenger_modern":"genpasswagmodern.sms",
    "passenger_steam":"genpasswagsteam.sms",
}

AUTO_SOUND_BY_TYPE = {
    "flatcar":"freight_medium",
    "boxcar":"freight_medium",
    "hopper":"freight_heavy",
    "passenger":"passenger_modern",
}

def resolve_auto_sound(wagon_type):
    if wagon_type not in AUTO_SOUND_BY_TYPE:
        raise ValueError(f"No auto mapping for {wagon_type}")
    return AUTO_SOUND_BY_TYPE[wagon_type]

def resolve_sound(profile_name, assets_dir):
    """
    Resolve sound include path from SOUND_PROFILES.
    Removes legacy creator_root dependency.
    """

    if profile_name not in SOUND_PROFILES:
        raise ValueError(
            f"Unknown sound_profile: {profile_name}"
        )

    include_path = SOUND_PROFILES[profile_name]

    # Replace legacy token with assets root
    include_path = include_path.replace(
        "{COMMON}",
        str(assets_dir / "common")
    )

    return include_path