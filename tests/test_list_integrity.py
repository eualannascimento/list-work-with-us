import csv
import re
from pathlib import Path

from scripts.segment_macro_map import MACRO_SEGMENTS
from src.py.functions.df_operations import validate_url
from src.py.functions.md_operations import generate_markdown_table, load_header
from src.py.functions.platform_names import canonical_platform

ROOT = Path(__file__).resolve().parents[1]
LIST_PATH = ROOT / "src/data/input/list.csv"
HEADER_PATH = ROOT / "src/data/input/header.md"
README_PATH = ROOT / "README.md"
NEW_ITEMS_PATH = ROOT / "src/data/input/new_items.csv"
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def _rows():
    with LIST_PATH.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


class TestListIntegrity:
    def test_rows_are_well_formed(self):
        rows = _rows()
        assert rows
        urls = []
        for row in rows:
            assert row["Status da URL"] in {"0", "1"}
            assert DATE.fullmatch(row["Data de Entrada"])
            assert row["Nome da Empresa"].strip()
            assert row["Segmento da Empresa"] in MACRO_SEGMENTS
            assert row["Plataforma"] == canonical_platform(row["Plataforma"])
            assert validate_url(row["URL"])
            urls.append(row["URL"])
        assert len(urls) == len(set(urls))

    def test_readme_matches_generator(self):
        rows = _rows()
        header = load_header(str(HEADER_PATH))
        expected = f"{header}\n\n{generate_markdown_table(rows)}"
        assert README_PATH.read_text(encoding="utf-8") == expected

    def test_new_items_file_has_no_pending_rows(self):
        with NEW_ITEMS_PATH.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        assert rows == []
