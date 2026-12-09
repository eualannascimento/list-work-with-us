from src.py.functions.platform_names import canonical_platform


class TestCanonicalPlatform:
    def test_aliases(self):
        assert canonical_platform("PandaPe") == "PandaPé"
        assert canonical_platform("PandaPé") == "PandaPé"
        assert canonical_platform("Teamtailor") == "TeamTailor"
        assert canonical_platform("OracleCloud") == "Oracle Cloud"
        assert canonical_platform("Oracle Cloud") == "Oracle Cloud"
        assert canonical_platform("Solides") == "Sólides"
        assert canonical_platform("Infojobs") == "InfoJobs"
        assert canonical_platform("Inhire") == "InHire"

    def test_unknown_name_stays(self):
        assert canonical_platform("SuccessFactors RCM") == "SuccessFactors RCM"
        assert canonical_platform("Gupy") == "Gupy"

    def test_empty(self):
        assert canonical_platform("") == ""
        assert canonical_platform("  Gupy  ") == "Gupy"
