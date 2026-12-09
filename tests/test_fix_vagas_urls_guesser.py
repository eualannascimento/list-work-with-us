from unittest.mock import MagicMock, patch

from scripts.fix_vagas_urls_guesser import is_valid_ats


class TestIsValidAts:
    @patch("scripts.fix_vagas_urls_guesser.requests.Session")
    def test_verifica_tls(self, mock_session_cls):
        session = MagicMock()
        response = MagicMock(status_code=404, url="https://acme.gupy.io")
        session.get.return_value = response
        mock_session_cls.return_value = session

        assert is_valid_ats("Acme") is None
        assert session.get.call_count > 0
        for call in session.get.call_args_list:
            assert call.kwargs["verify"] is True
            assert call.kwargs["timeout"] == 4
