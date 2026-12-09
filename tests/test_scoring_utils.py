from scripts.scoring_utils import (
    compute_score,
    load_scoring_config,
    normalize_name,
    should_exclude_name,
)


class TestNormalizeName:
    def test_keeps_santander(self):
        assert normalize_name("Santander") == "santander"
        assert normalize_name("Santander Brasil") == "santander"

    def test_strips_company_suffix(self):
        assert normalize_name("Empresa S/A") == "empresa"
        assert normalize_name("Empresa SA") == "empresa"
        assert normalize_name("Foo Holding") == "foo"

    def test_does_not_cut_inside_word(self):
        assert normalize_name("Brasileira") == "brasileira"


class TestScore:
    def test_sums_weights(self):
        config = {
            "signals": {
                "b3_listed": 3,
                "revenue_1b_plus": 2,
                "employees_2000_plus": 2,
                "top_sector_leader": 2,
                "fortune_global_br": 2,
            }
        }
        assert compute_score({"b3": True, "revenue": True}, config) == 5
        assert compute_score({}, config) == 0

    def test_real_config_min_score(self):
        config = load_scoring_config()
        assert config["min_score"] == 4

    def test_exclude_pattern(self):
        config = {"exclude_name_patterns": ["consulting"]}
        assert should_exclude_name("Foo Consulting", config) is True
        assert should_exclude_name("Nubank", config) is False
