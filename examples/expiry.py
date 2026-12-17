def expired(age_seconds):
    """Expire the token exactly 60 seconds after issuance."""
    return age_seconds > 60
