from flakeharbor.domain.privacy import sanitize_mapping, sanitize_text


def test_sanitize_mapping_uses_allowlist_and_masks_sensitive_names() -> None:
    result = sanitize_mapping({"TZ": "UTC", "TOKEN": "gho_supersecret", "CI": "true"})
    assert result == {"TZ": "UTC", "CI": "true"}


def test_sanitize_text_masks_secret_lines_and_tokens() -> None:
    text = sanitize_text("TOKEN=gho_supersecret\nsafe line")
    assert "gho_supersecret" not in text
    assert "TOKEN=[REDACTED]" in text
