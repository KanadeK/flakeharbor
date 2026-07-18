from flakeharbor.domain.privacy import sanitize_mapping, sanitize_text


def test_sanitize_mapping_uses_allowlist_and_masks_sensitive_names() -> None:
    result = sanitize_mapping({"TZ": "UTC", "TOKEN": "gho" + "_supersecret", "CI": "true"})
    assert result == {"TZ": "UTC", "CI": "true"}


def test_sanitize_text_masks_secret_lines_and_tokens() -> None:
    secret_like_value = "gho" + "_supersecret"
    text = sanitize_text(f"TOKEN={secret_like_value}\nsafe line")
    assert secret_like_value not in text
    assert "TOKEN=[REDACTED]" in text
