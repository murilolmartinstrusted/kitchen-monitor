#!/usr/bin/env python3
"""Confere se spec.md segue o modelo da skill safe-spec."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REQUIRED_SECTIONS = [
    "Por quê",
    "Decisões fechadas",
    "Regras",
    "Critérios de aceite",
    "Fora do escopo",
    "Decisões técnicas",
    "Modelo de dados",
    "Contrato da API",
    "Slices verticais",
    "Diagrama end-to-end",
]

SLICE_OPENING = (
    "Cada slice atravessa banco → API → tela, termina com a verificação "
    "do projeto passando e o fluxo conferido no navegador, e vira um commit."
)

SLICE_FIELDS = ["Entrega", "Critérios", "Muda", "No navegador"]

CODE_FENCE_ALLOWED = {
    "Modelo de dados",
    "Contrato da API",
    "Diagrama end-to-end",
}

PLACEHOLDER_RE = re.compile(
    r"(?i)(\bTODO\b|\bTBD\b|\bFIXME\b|\{\{|\}\}|\[preencher\]|lorem ipsum|"
    r"<nome da feature>|<título>|<tema da decisão|<escolha concreta|"
    r"<2 a 4 linhas>|<Três a seis linhas>)"
)

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
RULE_RE = re.compile(r"\*\*R(\d+)\.\s+.+?\*\*", re.DOTALL)
CA_RE = re.compile(r"^\|\s*(CA-\d+)\s*\|\s*(S\d+)\s*\|\s*([^|]+)\|", re.MULTILINE)
SLICE_HEADING_RE = re.compile(r"^S(\d+)\.\s+\S+")
FENCE_RE = re.compile(r"^```(\w*)\s*$")
NA_RE = re.compile(r"(?i)não se aplica")
EARS_RE = re.compile(
    r"(?i)(o sistema deve|a API deve|a tela deve|a busca deve|"
    r"quando .+ deve|enquanto .+ deve|se .+ então .+ deve|onde .+ deve|"
    r"deve )"
)
IMPL_LEAK_RE = re.compile(
    r"(?i)("
    r"\b(?:app|lib|components|src|pages)/[\w./-]+|"
    r"\b[\w/-]+\.(?:tsx?|jsx?|py|mjs)\b|"
    r"\barquivo:linha\b|"
    r"(?<![\w/]):\d{1,4}\b"
    r")"
)
MERMAID_BAD_RE = re.compile(r"(;|>=|<=|#)")


def skill_root() -> Path:
    return Path(__file__).resolve().parent.parent


def nonempty_lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def is_na(text: str) -> bool:
    lines = nonempty_lines(text)
    return bool(lines) and NA_RE.search(lines[0]) is not None and len(lines) <= 3


def parse_markdown(markdown: str) -> dict:
    title = ""
    intro: list[str] = []
    sections: dict[str, str] = {}
    section_order: list[str] = []
    current_h2: str | None = None
    buffers: dict[str, list[str]] = {}
    fences: list[tuple[str | None, str, str]] = []
    in_fence = False
    fence_lang = ""
    fence_body: list[str] = []
    fence_section: str | None = None

    for raw_line in markdown.splitlines():
        fence = FENCE_RE.match(raw_line)
        if fence:
            if not in_fence:
                in_fence = True
                fence_lang = fence.group(1)
                fence_body = []
                fence_section = current_h2
            else:
                fences.append((fence_section, fence_lang, "\n".join(fence_body)))
                in_fence = False
            if current_h2 is not None:
                buffers[current_h2].append(raw_line)
            elif title:
                intro.append(raw_line)
            continue

        if in_fence:
            fence_body.append(raw_line)
            if current_h2 is not None:
                buffers[current_h2].append(raw_line)
            elif title:
                intro.append(raw_line)
            continue

        heading = HEADING_RE.match(raw_line)
        if heading:
            level = len(heading.group(1))
            text = heading.group(2).strip()
            if level == 1 and not title:
                title = text
                continue
            if level == 2:
                current_h2 = text
                section_order.append(text)
                buffers.setdefault(current_h2, [])
                continue

        if current_h2 is not None:
            buffers[current_h2].append(raw_line)
        elif title:
            intro.append(raw_line)

    for name, lines in buffers.items():
        sections[name] = "\n".join(lines).strip()

    return {
        "title": title,
        "intro": "\n".join(intro).strip(),
        "sections": sections,
        "section_order": section_order,
        "fences": fences,
        "unclosed_fence": in_fence,
    }


def table_headers(section: str) -> list[str]:
    for line in section.splitlines():
        if line.strip().startswith("|") and "---" not in line:
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if cells and cells[0]:
                return cells
    return []


def table_rows(section: str) -> list[list[str]]:
    rows: list[list[str]] = []
    seen_header = False
    for line in section.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        if re.match(r"^\|\s*-+", stripped):
            seen_header = True
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if not seen_header:
            continue
        rows.append(cells)
    return rows


def split_slices(section: str) -> list[tuple[str, str]]:
    slices: list[tuple[str, str]] = []
    current: str | None = None
    buf: list[str] = []
    for line in section.splitlines():
        heading = HEADING_RE.match(line)
        if heading and len(heading.group(1)) == 3:
            if current is not None:
                slices.append((current, "\n".join(buf).strip()))
            current = heading.group(2).strip()
            buf = []
            continue
        if current is not None:
            buf.append(line)
    if current is not None:
        slices.append((current, "\n".join(buf).strip()))
    return slices


def field_value(body: str, field: str) -> str | None:
    pattern = re.compile(
        rf"(?im)^(?:\*\*)?{re.escape(field)}:(?:\*\*)?\s*(.+?)(?=\n(?:\*\*)?(?:Entrega|Critérios|Muda|No navegador|Verificação manual):|\Z)",
        re.DOTALL,
    )
    match = pattern.search(body)
    if not match:
        return None
    return match.group(1).strip()


def rule_blocks(section: str) -> list[tuple[int, str]]:
    matches = list(RULE_RE.finditer(section))
    blocks: list[tuple[int, str]] = []
    for index, match in enumerate(matches):
        start = match.start()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(section)
        blocks.append((int(match.group(1)), section[start:end].strip()))
    return blocks


def check_spec(path: Path) -> list[str]:
    errors: list[str] = []
    if not path.is_file():
        return [f"arquivo não encontrado: {path}"]

    markdown = path.read_text(encoding="utf-8")
    if not markdown.strip():
        return ["spec.md está vazio"]

    parsed = parse_markdown(markdown)
    title = parsed["title"]
    intro = parsed["intro"]
    sections: dict[str, str] = parsed["sections"]
    section_order: list[str] = parsed["section_order"]

    if not title:
        errors.append("falta título de nível 1 (# Spec: …)")
    elif not title.startswith("Spec:"):
        errors.append("o título deve começar com 'Spec:'")
    elif PLACEHOLDER_RE.search(title):
        errors.append("o título ainda contém placeholder")

    intro_lines = nonempty_lines(intro)
    if len(intro_lines) < 2 or len(intro_lines) > 4:
        errors.append("o cabeçalho precisa de 2 a 4 linhas depois do título")
    elif any(PLACEHOLDER_RE.search(line) for line in intro_lines):
        errors.append("o cabeçalho ainda contém placeholder")

    if section_order != REQUIRED_SECTIONS:
        errors.append(
            "as seções ## devem existir nesta ordem e com estes nomes: "
            + " | ".join(REQUIRED_SECTIONS)
        )
        missing = [name for name in REQUIRED_SECTIONS if name not in sections]
        extra = [name for name in section_order if name not in REQUIRED_SECTIONS]
        for name in missing:
            errors.append(f"falta a seção obrigatória: ## {name}")
        for name in extra:
            errors.append(f"seção ## não prevista no modelo: {name}")

    if parsed["unclosed_fence"]:
        errors.append("há bloco de código sem fechamento")

    for section_name, lang, body in parsed["fences"]:
        if section_name not in CODE_FENCE_ALLOWED:
            errors.append(
                f"bloco de código só é permitido em Modelo de dados, "
                f"Contrato da API e Diagrama end-to-end (encontrado em {section_name or 'cabeçalho'})"
            )
        if section_name == "Diagrama end-to-end" and lang != "mermaid":
            errors.append("o Diagrama end-to-end deve ser um bloco mermaid")
        if section_name in {"Modelo de dados", "Contrato da API"} and lang == "mermaid":
            errors.append(f"mermaid só entra em Diagrama end-to-end, não em {section_name}")
        if section_name == "Diagrama end-to-end":
            if "sequenceDiagram" not in body:
                errors.append("o diagrama deve ser um sequenceDiagram")
            if MERMAID_BAD_RE.search(body):
                errors.append(
                    "no Mermaid, evite ; >= <= e # nas mensagens; escreva a fronteira em palavras"
                )
            if not re.search(r"(?m)^\s*participant\s+\S+", body):
                errors.append("o diagrama precisa de participantes (ator, tela, API, banco)")
            if "Note over" not in body:
                errors.append("o diagrama precisa de Note over por etapa, com o slice")

    for name in REQUIRED_SECTIONS:
        body = sections.get(name, "")
        if name not in sections:
            continue
        if not nonempty_lines(body):
            errors.append(f"a seção '{name}' está vazia; se não se aplica, explique o motivo")
        elif PLACEHOLDER_RE.search(body):
            errors.append(f"a seção '{name}' ainda contém placeholder")

    porque = sections.get("Por quê", "")
    if porque and not is_na(porque):
        count = len(nonempty_lines(porque))
        if count < 3 or count > 6:
            errors.append("Por quê precisa de três a seis linhas")

    decisoes = sections.get("Decisões fechadas", "")
    if decisoes and not is_na(decisoes):
        headers = table_headers(decisoes)
        if headers[:3] != ["Decisão", "Escolha", "Por quê"]:
            errors.append("Decisões fechadas precisa da tabela Decisão | Escolha | Por quê")
        elif not table_rows(decisoes):
            errors.append("Decisões fechadas precisa de pelo menos uma linha")

    regras = sections.get("Regras", "")
    rule_ids: list[int] = []
    if regras and not is_na(regras):
        blocks = rule_blocks(regras)
        if not blocks:
            errors.append("Regras precisa de itens no formato **R1. Nome.**")
        rule_ids = [rule_id for rule_id, _ in blocks]
        if rule_ids != list(range(1, len(rule_ids) + 1)):
            errors.append("as regras devem ser R1, R2, … em sequência, sem buraco")
        for rule_id, block in blocks:
            if "Exemplo:" not in block:
                errors.append(f"R{rule_id} precisa de um Exemplo: com valores reais")
            if not EARS_RE.search(block):
                errors.append(f"R{rule_id} precisa de um molde EARS com 'deve'")
            if IMPL_LEAK_RE.search(block):
                errors.append(f"R{rule_id} não pode citar arquivo, função interna ou linha")

    criterios = sections.get("Critérios de aceite", "")
    covered_rules: set[int] = set()
    ca_ids: list[str] = []
    if criterios and not is_na(criterios):
        if not nonempty_lines(criterios)[0].lower().startswith("valores padrão"):
            errors.append("Critérios de aceite deve começar com a linha Valores padrão:")
        headers = table_headers(criterios)
        expected = ["ID", "Slice", "Regra", "Quando…", "Então…"]
        if headers[:5] != expected:
            errors.append(
                "Critérios de aceite precisa da tabela ID | Slice | Regra | Quando… | Então…"
            )
        rows = table_rows(criterios)
        if not rows:
            errors.append("Critérios de aceite precisa de pelo menos um CA")
        for row in rows:
            if len(row) < 5:
                errors.append(f"linha de critério incompleta: {' | '.join(row)}")
                continue
            ca_ids.append(row[0])
            regra_cell = row[2]
            if regra_cell != "—":
                for found in re.findall(r"R(\d+)", regra_cell):
                    covered_rules.add(int(found))
        expected_cas = [f"CA-{index:02d}" for index in range(1, len(ca_ids) + 1)]
        if ca_ids != expected_cas:
            errors.append("os critérios devem ser CA-01, CA-02, … em sequência, sem buraco")
        missing_rules = [f"R{rule_id}" for rule_id in rule_ids if rule_id not in covered_rules]
        if missing_rules:
            errors.append(
                "toda regra precisa de pelo menos um critério: faltam " + ", ".join(missing_rules)
            )

    fora = sections.get("Fora do escopo", "")
    if fora and not is_na(fora):
        items = [line for line in fora.splitlines() if re.match(r"^\s*[-*]\s+\S+", line)]
        if not items:
            errors.append("Fora do escopo precisa de uma lista, um item por linha")

    tecnicas = sections.get("Decisões técnicas", "")
    if tecnicas and not is_na(tecnicas):
        headers = table_headers(tecnicas)
        expected = ["Decisão", "Por quê", "Alternativa descartada", "Volta atrás?"]
        if headers[:4] != expected:
            errors.append(
                "Decisões técnicas precisa da tabela "
                "Decisão | Por quê | Alternativa descartada | Volta atrás?"
            )
        elif not table_rows(tecnicas):
            errors.append("Decisões técnicas precisa de pelo menos uma linha")
        for row in table_rows(tecnicas):
            if len(row) >= 4 and not re.match(r"(?i)^(sim|não)\b", row[3]):
                errors.append(f"Volta atrás? deve começar com sim ou não: {row[0]}")

    modelo = sections.get("Modelo de dados", "")
    if modelo and not is_na(modelo):
        headers = table_headers(modelo)
        if headers[:4] != ["Coluna", "Tipo", "Slice", "Observação"]:
            errors.append("Modelo de dados precisa da tabela Coluna | Tipo | Slice | Observação")
        if "### Migrações" not in modelo and "## Migrações" not in modelo:
            # H3 Migrações is stored inside the H2 body
            if not re.search(r"(?m)^### Migrações\s*$", modelo):
                errors.append("Modelo de dados precisa da subseção ### Migrações")
        if re.search(r"(?i)\b(ALTER TABLE|CREATE TABLE|ADD COLUMN)\b", modelo):
            errors.append("Modelo de dados não deve trazer SQL; descreva a migração em texto")

    contrato = sections.get("Contrato da API", "")
    if contrato and not is_na(contrato):
        if not re.search(r"(?m)^### (GET|POST|PUT|PATCH|DELETE) ", contrato):
            errors.append("Contrato da API precisa de um bloco ### MÉTODO /caminho (Sx: novo|muda)")
        if not re.search(r"(?m)^\| Status \| code \|", contrato):
            errors.append(
                "Contrato da API precisa da tabela Status | code | Quando | "
                "Corpo além de code e message | message"
            )

    slices_section = sections.get("Slices verticais", "")
    slice_ids: list[int] = []
    if slices_section:
        if SLICE_OPENING not in slices_section:
            errors.append("Slices verticais deve começar com a frase padrão do modelo")
        slices = split_slices(slices_section)
        if len(slices) < 2 or len(slices) > 4:
            errors.append("a feature deve ter de dois a quatro slices; mais que isso, divida")
        for name, body in slices:
            match = SLICE_HEADING_RE.match(name)
            if not match:
                errors.append(f"slice '{name}' deve usar o formato 'S1. Título'")
                continue
            slice_ids.append(int(match.group(1)))
            for field in SLICE_FIELDS:
                value = field_value(body, field)
                if not value:
                    errors.append(f"{name}: falta o campo {field}:")
                elif PLACEHOLDER_RE.search(value):
                    errors.append(f"{name}: o campo {field}: ainda contém placeholder")
            if IMPL_LEAK_RE.search(body):
                errors.append(f"{name}: não cite arquivo, função, componente ou teste")
        if slice_ids and slice_ids != list(range(1, len(slice_ids) + 1)):
            errors.append("os slices devem ser S1, S2, … em sequência")

    diagrama = sections.get("Diagrama end-to-end", "")
    if diagrama and not is_na(diagrama):
        if not any(section == "Diagrama end-to-end" for section, _, _ in parsed["fences"]):
            errors.append("Diagrama end-to-end precisa de um bloco mermaid")

    leak_sections = [
        "Por quê",
        "Decisões fechadas",
        "Regras",
        "Critérios de aceite",
        "Fora do escopo",
        "Decisões técnicas",
        "Slices verticais",
    ]
    for name in leak_sections:
        body = sections.get(name, "")
        if body and IMPL_LEAK_RE.search(body):
            errors.append(
                f"a seção '{name}' cita caminho de arquivo, extensão de código ou número de linha"
            )

    if "specs" in path.resolve().parts:
        leftover_challenge = path.parent / "challenge.md"
        progress = path.parent / "progress.md"
        if progress.is_file() and leftover_challenge.is_file():
            errors.append(
                "challenge.md ainda existe depois de progress.md; apague o desafio após as correções"
            )

    return errors


def print_result(path: Path, errors: list[str]) -> int:
    if errors:
        print(f"INVALID {path}")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"VALID {path}")
    return 0


def self_test() -> int:
    import tempfile

    root = skill_root()
    valid = root / "fixtures" / "valid-feature" / "spec.md"
    invalid = root / "fixtures" / "invalid-feature" / "spec.md"
    valid_errors = check_spec(valid)
    invalid_errors = check_spec(invalid)

    failed = False
    if valid_errors:
        failed = True
        print("SELF-TEST FAIL: fixture válida foi rejeitada")
        for error in valid_errors:
            print(f"- {error}")
    else:
        print(f"SELF-TEST PASS: fixture válida aceita ({valid})")

    if not invalid_errors:
        failed = True
        print("SELF-TEST FAIL: fixture inválida foi aceita")
    else:
        print(f"SELF-TEST PASS: fixture inválida rejeitada ({len(invalid_errors)} erros)")
        for error in invalid_errors:
            print(f"- {error}")

    with tempfile.TemporaryDirectory() as tmp:
        feature = Path(tmp) / "specs" / "fixture-challenge"
        feature.mkdir(parents=True)
        spec_copy = feature / "spec.md"
        spec_copy.write_text(valid.read_text(encoding="utf-8"), encoding="utf-8")
        (feature / "progress.md").write_text("# Progress\n", encoding="utf-8")
        (feature / "challenge.md").write_text("# Challenge\n", encoding="utf-8")
        leftover_errors = check_spec(spec_copy)
        if not any("challenge.md" in error for error in leftover_errors):
            failed = True
            print("SELF-TEST FAIL: leftover challenge.md não foi detectado")
        else:
            print("SELF-TEST PASS: leftover challenge.md detectado")

        (feature / "challenge.md").unlink()
        cleaned_errors = check_spec(spec_copy)
        if cleaned_errors:
            failed = True
            print("SELF-TEST FAIL: spec válido em specs/ foi rejeitado após apagar challenge.md")
            for error in cleaned_errors:
                print(f"- {error}")
        else:
            print("SELF-TEST PASS: spec válido em specs/ aceito após apagar challenge.md")

        broken = valid.read_text(encoding="utf-8").replace(
            "| CA-01 | S1 | R1 |",
            "| CA-01 | S1 | — |",
        )
        broken_file = Path(tmp) / "broken-spec.md"
        broken_file.write_text(broken, encoding="utf-8")
        broken_errors = check_spec(broken_file)
        if not any("toda regra precisa" in error for error in broken_errors):
            failed = True
            print("SELF-TEST FAIL: regra sem critério não foi detectada")
            for error in broken_errors:
                print(f"- {error}")
        else:
            print("SELF-TEST PASS: regra sem critério detectada")

    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Confere specs/<feature>/spec.md da skill safe-spec."
    )
    parser.add_argument("spec", nargs="?", help="Caminho para spec.md")
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Roda o check contra as fixtures da skill",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()
    if not args.spec:
        parser.error("informe o caminho de spec.md ou use --self-test")
    path = Path(args.spec)
    return print_result(path, check_spec(path))


if __name__ == "__main__":
    sys.exit(main())
