import pytest

from src.py.functions.md_operations import generate_markdown_table, load_header


class TestGenerateMarkdownTable:
    def test_generates_header(self):
        data = [{"Nome da Empresa": "Test", "URL": "https://test.com"}]
        result = generate_markdown_table(data)
        assert "| Nome da Empresa (+ Link do Trabalhe Conosco) |" in result
        assert "| --- |" in result

    def test_generates_links(self):
        data = [{"Nome da Empresa": "Empresa X", "URL": "https://x.com/jobs"}]
        result = generate_markdown_table(data)
        assert "| [Empresa X](https://x.com/jobs) |" in result

    def test_includes_segment_and_platform(self):
        data = [
            {
                "Nome da Empresa": "Empresa X",
                "URL": "https://x.com/jobs",
                "Segmento da Empresa": "Tecnologia",
                "Plataforma": "Gupy",
            }
        ]
        result = generate_markdown_table(data)
        assert "| Tecnologia | Gupy |" in result

    def test_multiple_rows(self):
        data = [
            {"Nome da Empresa": "A", "URL": "https://a.com", "Segmento da Empresa": "Saúde", "Plataforma": "Gupy"},
            {"Nome da Empresa": "B", "URL": "https://b.com", "Segmento da Empresa": "Saúde", "Plataforma": "Gupy"},
            {"Nome da Empresa": "C", "URL": "https://c.com", "Segmento da Empresa": "Saúde", "Plataforma": "Gupy"},
        ]
        result = generate_markdown_table(data)
        lines = result.strip().split("\n")
        assert len(lines) == 5

    def test_empty_data(self):
        result = generate_markdown_table([])
        lines = result.strip().split("\n")
        # only header + separator
        assert len(lines) == 2

    def test_special_characters_in_name(self):
        data = [{"Nome da Empresa": "Empresa & Co.", "URL": "https://e.com"}]
        result = generate_markdown_table(data)
        assert "Empresa & Co." in result

    def test_escapes_pipe_in_cells(self):
        data = [{
            "Nome da Empresa": "A|B",
            "URL": "https://a.com",
            "Segmento da Empresa": "X|Y",
            "Plataforma": "P|Q",
        }]
        result = generate_markdown_table(data)
        assert r"A\|B" in result
        assert r"X\|Y" in result
        assert r"P\|Q" in result

    def test_replaces_newline_inside_cell(self):
        data = [{"Nome da Empresa": "A\nB", "URL": "https://a.com"}]
        result = generate_markdown_table(data)
        data_row = result.strip().split("\n")[-1]
        assert "A B" in data_row
        assert "\n" not in data_row

    def test_encodes_parentheses_in_url(self):
        data = [{"Nome da Empresa": "A", "URL": "https://a.com/x_(y)"}]
        result = generate_markdown_table(data)
        assert "(https://a.com/x_%28y%29)" in result

    def test_encodes_pipe_in_url(self):
        data = [{"Nome da Empresa": "A|B", "URL": "https://jobs.example.com/a|b"}]
        result = generate_markdown_table(data)
        assert "(https://jobs.example.com/a%7Cb)" in result
        assert r"[A\|B]" in result


class TestLoadHeader:
    def test_loads_content(self, tmp_header_md):
        content = load_header(tmp_header_md)
        assert "# Trabalhe Conosco" in content
        assert "Lista de empresas." in content

    def test_returns_string(self, tmp_header_md):
        content = load_header(tmp_header_md)
        assert isinstance(content, str)

    def test_preserves_newlines(self, tmp_path):
        file_path = tmp_path / "header.md"
        file_path.write_text("Line 1\nLine 2\nLine 3", encoding="utf-8")
        content = load_header(str(file_path))
        assert content.count("\n") == 2
