"""Gera a documentação DOCX do projeto a partir do código e das fontes versionadas."""

import argparse
import ast
import json
from pathlib import Path

from docx import Document


ROOT = Path(__file__).resolve().parents[2]
DOCS_DIR = ROOT / "Docs"
SOURCE_DIR = DOCS_DIR / "sources"
DEFAULT_OUTPUT_DIR = DOCS_DIR / "output"
CODE_PATHS = [
    ROOT / "Backend",
    ROOT / "Frontend",
    ROOT / "deploy",
    ROOT / "scripts",
    DOCS_DIR / "scripts",
    DOCS_DIR / "sources",
]
ROOT_FILES = [
    ROOT / ".gitignore",
    ROOT / ".dockerignore",
    ROOT / "README.md",
    ROOT / "LICENSE",
    ROOT / "requirements.txt",
    ROOT / "pytest.ini",
    ROOT / "docker-compose.yml",
    ROOT / "Dockerfile",
    ROOT / ".env.example",
    ROOT / "package.json",
]
TEXT_SUFFIXES = {
    ".py",
    ".html",
    ".css",
    ".js",
    ".md",
    ".txt",
    ".yml",
    ".yaml",
    ".conf",
    ".example",
}
SKIP_PARTS = {
    "__pycache__",
    "staticfiles",
    "media",
    "output",
    ".git",
    ".pytest_cache",
    "vendor",
    "build",
}


def adicionar_markdown(document, markdown_text):
    """Converte um markdown simples para headings e parágrafos no DOCX."""

    for raw_line in markdown_text.splitlines():
        line = raw_line.rstrip()
        if not line:
            continue
        if line.startswith("### "):
            document.add_heading(line[4:], level=3)
        elif line.startswith("## "):
            document.add_heading(line[3:], level=2)
        elif line.startswith("# "):
            document.add_heading(line[2:], level=1)
        elif line.startswith("- "):
            document.add_paragraph(line[2:], style="List Bullet")
        else:
            document.add_paragraph(line)


def coletar_arquivos_documentaveis():
    """Varre os diretórios versionados e retorna apenas arquivos textuais úteis."""

    files = []
    for root_path in CODE_PATHS:
        if not root_path.exists():
            continue
        for path in sorted(root_path.rglob("*")):
            if not path.is_file():
                continue
            if any(part in SKIP_PARTS for part in path.parts):
                continue
            if path.suffix.lower() in TEXT_SUFFIXES:
                files.append(path)

    for path in ROOT_FILES:
        if path.exists():
            files.append(path)

    for path in sorted(DOCS_DIR.glob("*.md")):
        if path.exists():
            files.append(path)

    return files


def inferir_proposito_arquivo(path):
    """Gera uma descrição curta do papel do arquivo dentro do projeto."""

    relative = path.relative_to(ROOT).as_posix()
    if "templates/" in relative:
        return "Template HTML responsável por renderizar uma interface server-side do sistema."
    if "static/css" in relative:
        return "Folha de estilos local da interface, sem dependências externas."
    if "static/js" in relative:
        return "Script local para interações básicas da interface."
    if path.name == "models.py":
        return "Define as entidades persistidas e os contratos de dados do módulo."
    if path.name == "views.py":
        return "Orquestra o fluxo HTTP entre modelos, formulários e templates."
    if path.name == "forms.py":
        return "Declara formulários e validações de entrada."
    if path.name == "admin.py":
        return "Configura o painel administrativo do Django para o módulo."
    if path.name == "urls.py":
        return "Mapeia URLs para as views do módulo."
    if path.name == "settings.py":
        return "Centraliza as configurações globais do projeto Django."
    if path.name == "generate_docs.py":
        return "Gera os arquivos DOCX de documentação a partir das fontes e do código."
    if path.suffix == ".md":
        return "Documento textual versionável que alimenta ou complementa a documentação formal."
    return "Arquivo de suporte do projeto que participa da operação, configuração ou documentação."


def extrair_simbolos(path):
    """Lista classes e funções do arquivo Python junto com suas docstrings."""

    if path.suffix != ".py":
        return {"classes": [], "functions": []}

    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError:
        return {"classes": [], "functions": []}

    classes = []
    functions = []
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            doc = ast.get_docstring(node)
            item = {"nome": node.name, "docstring": doc or "Sem docstring declarada."}
            classes.append(item)
        elif isinstance(node, ast.FunctionDef):
            doc = ast.get_docstring(node)
            item = {"nome": node.name, "docstring": doc or "Sem docstring declarada."}
            functions.append(item)
    return {"classes": classes, "functions": functions}


def explicar_linha(stripped):
    """Produz uma explicação curta para cada linha do arquivo."""

    if not stripped:
        return "Linha em branco usada para separar blocos lógicos."
    if stripped.startswith(("import ", "from ")):
        return "Importa dependências ou símbolos necessários para o arquivo."
    if stripped.startswith("@"):
        return "Aplica um decorador ou metadado ao bloco seguinte."
    if stripped.startswith('"""'):
        return "Inicia ou encerra uma docstring com observações de manutenção."
    if stripped.startswith("class "):
        return "Declara uma classe que organiza comportamento ou estrutura de dados."
    if stripped.startswith("def "):
        return "Declara uma função ou método executável do arquivo."
    if stripped.startswith(("if ", "elif ", "else:", "for ", "while ", "with ", "try:", "except ", "return ")):
        return "Controla o fluxo de execução da lógica implementada."
    if "models." in stripped and "=" in stripped:
        return "Configura um campo ou relacionamento do modelo persistido."
    if "forms." in stripped and "=" in stripped:
        return "Declara um campo ou widget de formulário."
    if stripped.startswith("<") and stripped.endswith(">"):
        return "Estrutura um elemento do template HTML."
    if stripped.startswith("{#"):
        return "Comentário de manutenção do template."
    if stripped.startswith("{%") or stripped.startswith("{{"):
        return "Usa instruções ou variáveis do mecanismo de templates."
    if stripped.startswith((".", "--")):
        return "Configura uma regra de estilo ou variável visual."
    if stripped.startswith("//"):
        return "Comentário de manutenção do JavaScript."
    if "=" in stripped:
        return "Atribui um valor, configuração ou resultado a uma variável ou atributo."
    if stripped.startswith("#"):
        return "Comentário de apoio para documentação ou manutenção."
    return "Compõe a implementação detalhada do arquivo."


def construir_documento_arquivo(path, output_dir):
    """Cria o anexo DOCX detalhado de um arquivo do projeto."""

    relative = path.relative_to(ROOT)
    document = Document()
    document.add_heading(str(relative), level=0)
    document.add_paragraph(inferir_proposito_arquivo(path))

    symbols = extrair_simbolos(path)
    document.add_heading("Estruturas identificadas", level=1)

    document.add_paragraph("Classes:", style=None)
    if symbols["classes"]:
        for item in symbols["classes"]:
            document.add_paragraph(f"{item['nome']}: {item['docstring']}", style="List Bullet")
    else:
        document.add_paragraph("Nenhuma classe identificada.", style="List Bullet")

    document.add_paragraph("Funções:", style=None)
    if symbols["functions"]:
        for item in symbols["functions"]:
            document.add_paragraph(f"{item['nome']}: {item['docstring']}", style="List Bullet")
    else:
        document.add_paragraph("Nenhuma função identificada.", style="List Bullet")

    document.add_heading("Explicação linha a linha", level=1)
    table = document.add_table(rows=1, cols=3)
    header = table.rows[0].cells
    header[0].text = "Linha"
    header[1].text = "Código"
    header[2].text = "Explicação"

    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        row = table.add_row().cells
        row[0].text = str(line_number)
        row[1].text = line
        row[2].text = explicar_linha(line.strip())

    output_path = output_dir / "anexos" / f"{relative.as_posix().replace('/', '__')}.docx"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    document.save(output_path)
    return output_path


def construir_documento_mestre(output_dir, file_paths, appendix_paths):
    """Gera o documento mestre com contexto, fontes analíticas e mapa de anexos."""

    def caminho_seguro(path):
        try:
            return str(path.relative_to(ROOT))
        except ValueError:
            return str(path)

    document = Document()
    document.add_heading("Ecosistema-LabMaker - Documentação Mestra", level=0)
    document.add_paragraph(
        "Documento consolidado para contexto, restrições, decisões técnicas, pesquisa, trabalhos relacionados e inventário inicial de licenças."
    )

    for source_file in [
        "project_context.md",
        "research_notes.md",
        "related_work.md",
        "license_inventory.md",
    ]:
        adicionar_markdown(document, (SOURCE_DIR / source_file).read_text(encoding="utf-8"))

    document.add_heading("Mapa de módulos", level=1)
    modules = {}
    for path in file_paths:
        relative = path.relative_to(ROOT)
        key = relative.parts[0]
        modules.setdefault(key, 0)
        modules[key] += 1
    for module, count in sorted(modules.items()):
        document.add_paragraph(f"{module}: {count} arquivo(s) documentado(s).", style="List Bullet")

    document.add_heading("Anexos gerados", level=1)
    for appendix_path in appendix_paths:
        document.add_paragraph(caminho_seguro(appendix_path), style="List Bullet")

    output_path = output_dir / "Ecosistema-LabMaker-Documentacao-Mestra.docx"
    document.save(output_path)
    return output_path


def gravar_manifesto(output_dir, master_doc, appendices):
    """Registra os arquivos gerados e as fontes utilizadas na geração."""

    def serializar(path):
        try:
            return str(path.relative_to(ROOT))
        except ValueError:
            return str(path)

    manifest = {
        "master_document": serializar(master_doc),
        "appendices": [serializar(path) for path in appendices],
        "generated_from": [serializar(path) for path in coletar_arquivos_documentaveis()],
    }
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def main():
    """Ponto de entrada do gerador de documentação."""

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output-dir",
        default=str(DEFAULT_OUTPUT_DIR),
        help="Diretório de saída para os arquivos DOCX.",
    )
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    file_paths = coletar_arquivos_documentaveis()
    appendices = [construir_documento_arquivo(path, output_dir) for path in file_paths]
    master_doc = construir_documento_mestre(output_dir, file_paths, appendices)
    gravar_manifesto(output_dir, master_doc, appendices)
    print(f"Documentação gerada em: {output_dir}")


if __name__ == "__main__":
    main()
