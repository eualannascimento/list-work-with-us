def _cell(value):
    text = "" if value is None else str(value)
    text = text.replace("\r\n", " ").replace("\n", " ").replace("\r", " ")
    return text.replace("|", "\\|")


def _link_label(name):
    return _cell(name).replace("[", "\\[").replace("]", "\\]")


def _link_target(url):
    text = "" if url is None else str(url)
    text = text.replace("\r\n", "").replace("\n", "").replace("\r", "")
    return (
        text.replace("\\", "%5C")
        .replace(" ", "%20")
        .replace("|", "%7C")
        .replace("(", "%28")
        .replace(")", "%29")
    )


def generate_markdown_table(data):
    """Gera uma tabela em Markdown com links para as empresas."""
    table_md = '| Nome da Empresa (+ Link do Trabalhe Conosco) | Segmento | Plataforma |\n'
    table_md += '| --- | --- | --- |\n'
    for row in data:
        name = _link_label(row['Nome da Empresa'])
        url = _link_target(row['URL'])
        segment = _cell(row.get('Segmento da Empresa', ''))
        platform = _cell(row.get('Plataforma', ''))
        table_md += f"| [{name}]({url}) | {segment} | {platform} |\n"
    return table_md

def load_header(file_path):
    """Carrega o conteúdo do cabeçalho do arquivo."""
    with open(file_path, 'r', encoding='utf-8') as file:
        return file.read()