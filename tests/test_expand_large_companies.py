from unittest.mock import MagicMock

from scripts.expand_large_companies_br import (
    candidate_urls,
    detect_platform,
    parse_workers,
    slug_variants,
    try_url,
)


class TestSlugAndPlatform:
    def test_slug_variants_keep_compact_form(self):
        variants = slug_variants("Banco do Brasil")
        assert "bancodobrasil" in variants

    def test_candidate_urls_include_gupy(self):
        urls = candidate_urls("Acme")
        assert any(url.endswith(".gupy.io") for url in urls)

    def test_detect_platform_uses_canonical_names(self):
        assert detect_platform("https://acme.gupy.io") == "Gupy"
        assert detect_platform("https://acme.pandape.infojobs.com.br") == "PandaPé"
        assert detect_platform("https://acme.teamtailor.com") == "TeamTailor"
        assert detect_platform("https://x.oraclecloud.com/jobs") == "Oracle Cloud"
        assert detect_platform("https://acme.vagas.solides.com.br") == "Sólides"
        assert detect_platform("https://empresa.com.br/parceiro-solides") == "Site da Empresa"


class TestTryUrl:
    def test_verifica_tls_e_devolve_url_limpa(self):
        session = MagicMock()
        session.get.return_value = MagicMock(status_code=200, url="https://acme.gupy.io/")
        found = try_url(session, "https://acme.gupy.io")
        assert found == "https://acme.gupy.io"
        assert session.get.call_args.kwargs["verify"] is True
        assert session.get.call_args.kwargs["timeout"] == 6

    def test_rejeita_portal_generico(self):
        session = MagicMock()
        session.get.return_value = MagicMock(status_code=200, url="https://carreiras.gupy.io/")
        assert try_url(session, "https://acme.gupy.io") is None

    def test_rejeita_url_final_local(self):
        session = MagicMock()
        session.get.return_value = MagicMock(status_code=200, url="http://127.0.0.1/admin")
        assert try_url(session, "https://acme.gupy.io") is None


class TestParseWorkers:
    def test_default_and_invalid(self):
        assert parse_workers(None) == 20
        assert parse_workers("") == 20
        assert parse_workers("0") == 20
        assert parse_workers("10") == 10
