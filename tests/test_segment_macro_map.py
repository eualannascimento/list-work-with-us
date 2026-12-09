from scripts.segment_macro_map import canonical_segment


class TestCanonicalSegment:
    def test_keeps_macro(self):
        assert canonical_segment("Tecnologia") == "Tecnologia"

    def test_maps_known_alias(self):
        assert canonical_segment("Fintech") == "Financeiro"

    def test_rejects_unknown(self):
        assert canonical_segment("Nao Existe") is None
        assert canonical_segment("") is None
