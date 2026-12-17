def classify(title: str, body: str) -> str:
    """Classify bug reports based on their content."""

    text = f"{title} {body}".lower()

    if "traceback (most recent call last)" in text or "zerodivisionerror" in text:
        return "python_error"

    if "feature request" in text and "not a feature request" not in text:
        return "feature_request"

    if any(word in text for word in [
        "timeout", "connection refused", "network error"
    ]):
        return "network_error"

    if any(word in text for word in [
        "button", "layout", "alignment", "css"
    ]):
        return "ui_bug"

    if any(word in text for word in [
        "slow", "memory leak", "high cpu"
    ]):
        return "performance_issue"

    return "needs_review"