def is_valid_response(html):
    if not html:
        return False

    if len(html) < 500:
        return False

    blocked_keywords = [
        "captcha",
        "cloudflare",
        "access denied",
        "rate limit",
        "temporarily unavailable"
    ]

    html_lower = html.lower()

    for keyword in blocked_keywords:
        if keyword in html_lower:
            return False

    return True