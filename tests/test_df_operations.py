import pytest

from src.py.functions.df_operations import clean_url, validate_url


class TestCleanUrl:
    def test_removes_trailing_slash(self):
        assert clean_url("https://example.com/") == "https://example.com"

    def test_removes_multiple_trailing_slashes(self):
        assert clean_url("https://example.com///") == "https://example.com"

    def test_removes_trailing_spaces(self):
        assert clean_url("https://example.com   ") == "https://example.com"

    def test_removes_leading_spaces(self):
        assert clean_url("   https://example.com") == "https://example.com"

    def test_removes_spaces_and_slashes(self):
        assert clean_url("  https://example.com/  ") == "https://example.com"

    def test_preserves_path(self):
        assert clean_url("https://example.com/jobs") == "https://example.com/jobs"

    def test_preserves_query_params(self):
        url = "https://example.com/search?q=dev"
        assert clean_url(url) == url

    def test_empty_string(self):
        assert clean_url("") == ""

    def test_url_without_trailing_slash(self):
        url = "https://example.com"
        assert clean_url(url) == url


class TestValidateUrl:
    def test_valid_https_url(self):
        assert validate_url("https://example.com") is True

    def test_valid_http_url(self):
        assert validate_url("http://example.com") is True

    def test_valid_url_with_path(self):
        assert validate_url("https://example.com/jobs/search") is True

    def test_invalid_no_scheme(self):
        assert validate_url("example.com") is False

    def test_invalid_ftp_scheme(self):
        assert validate_url("ftp://example.com") is False

    def test_invalid_empty(self):
        assert validate_url("") is False

    def test_invalid_just_scheme(self):
        assert validate_url("https://") is False

    def test_valid_with_trailing_slash(self):
        assert validate_url("https://example.com/") is True

    def test_valid_with_spaces(self):
        assert validate_url("  https://example.com  ") is True

    def test_rejects_userinfo(self):
        assert validate_url("https://user:pass@example.com") is False

    def test_rejects_loopback(self):
        assert validate_url("http://127.0.0.1") is False
        assert validate_url("http://localhost/admin") is False
        assert validate_url("https://[::1]/") is False

    def test_rejects_metadata_and_private(self):
        assert validate_url("http://169.254.169.254/latest/meta-data") is False
        assert validate_url("http://10.1.1.1") is False
        assert validate_url("http://192.168.0.5") is False
        assert validate_url("http://100.64.0.1") is False

    def test_accepts_public_ip(self):
        assert validate_url("https://8.8.8.8") is True

    def test_rejects_internal_space(self):
        assert validate_url("https://example.com/a b") is False

    def test_rejects_local_suffix(self):
        assert validate_url("http://printer.local") is False
        assert validate_url("http://metadata.google.internal") is False

    def test_rejects_obfuscated_ip(self):
        assert validate_url("http://127.1/") is False
        assert validate_url("http://0x7f000001/") is False
        assert validate_url("http://0177.0.0.1/") is False
        assert validate_url("http://10.0.0.01/") is False
        assert validate_url("http://%31%32%37%2e%30%2e%30%2e%31/") is False
        assert validate_url("http://0xA9.0xFE.0xA9.0xFE/") is False

    def test_rejects_multicast_and_mapped_private(self):
        assert validate_url("http://224.0.0.1/") is False
        assert validate_url("http://[ff02::1]/") is False
        assert validate_url("http://[::ffff:100.64.0.1]/") is False
        assert validate_url("http://[::ffff:8.8.8.8]/") is True
