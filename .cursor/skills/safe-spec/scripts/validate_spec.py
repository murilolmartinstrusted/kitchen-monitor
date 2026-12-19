#!/usr/bin/env python3
"""Valida a estrutura de um spec.md gerado pela skill safe-spec."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REQUIRED_SECTIONS = [
    "O que será feito",
    "Por que",
    "Contexto",
    "Requisitos de conclusão",
    "Fatias verticais",
    "Decisões",
    "Comandos de teste",
]

SLICE_FIELDS = [
    "Objetivo",
    "Teste ponta a ponta",
    "Critério de pronto",
]

PLACEHOLDER_RE = re.compile(
    r"(?i)(\bTODO\b|\bTBD\b|\bFIXME\b|\{\{|\}\}|\[preencher\]|lorem ipsum|<título|<nome>|<feature-slug>|<comando)"
)

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
SLICE_HEADING_RE = re.compile(r"^Fatia\s+\d+\s*:", re.IGNORECASE)


def skill_root() -> Path:
    return Path(__file__).resolve().parent.parent


def split_sections(markdown: str) -> tuple[str, dict[str, str], list[tuple[str, str]]]:
    title = ""
    sections: dict[str, str] = {}
    slices: list[tuple[str, str]] = []
    current_h2: str | None = None
    current_h3: str | None = None
    buffers: dict[str, list[str]] = {}
    slice_buffers: list[tuple[str, list[str]]] = []

    for raw_line in markdown.splitlines():
        heading = HEADING_RE.match(raw_line)
        if heading:
            level = len(heading.group(1))
            text = heading.group(2).strip()
            if level == 1 and not title:
                title = text
                continue
            if level == 2:
                current_h3 = None
                current_h2 = text
                buffers.setdefault(current_h2, [])
                continue
            if level == 3 and current_h2 == "Fatias verticais":
                current_h3 = text
                slice_buffers.append((text, []))
                continue
        if current_h3 is not None and slice_buffers:
            slice_buffers[-1][1].append(raw_line)
        elif current_h2 is not None:
            buffers[current_h2].append(raw_line)

    for name, lines in buffers.items():
        sections[name] = "\n".join(lines).strip()
    slices = [(name, "\n".join(lines).strip()) for name, lines in slice_buffers]
    return title, sections, slices


def is_placeholder_only(text: str) -> bool:
    stripped = re.sub(r"\s+", " ", text).strip()
    if not stripped:
        return True
    if PLACEHOLDER_RE.search(stripped) and len(stripped) < 80:
        return True
    return False


def field_value(slice_body: str, field: str) -> str | None:
    pattern = re.compile(
        rf"\*\*{re.escape(field)}:\*\*\s*(.+?)(?=\n\s*\*\*|\Z)",
        re.IGNORECASE | re.DOTALL,
    )
    match = pattern.search(slice_body)
    if not match:
        return None
    return match.group(1).strip()


def validate_spec(path: Path) -> list[str]:
    errors: list[str] = []
    if not path.is_file():
        return [f"arquivo não encontrado: {path}"]

    markdown = path.read_text(encoding="utf-8")
    if not markdown.strip():
        return ["spec.md está vazio"]

    title, sections, slices = split_sections(markdown)

    if not title:
        errors.append("falta título de nível 1 (# Spec: …)")
    elif not title.lower().startswith("spec:"):
        errors.append("o título deve começar com 'Spec:'")
    elif PLACEHOLDER_RE.search(title):
        errors.append("o título ainda contém placeholder")

    for section in REQUIRED_SECTIONS:
        if section not in sections:
            errors.append(f"falta a seção obrigatória: ## {section}")
            continue
        body = sections[section]
        if section == "Fatias verticais":
            continue
        if is_placeholder_only(body):
            errors.append(f"a seção '{section}' está vazia ou só tem placeholder")
        elif PLACEHOLDER_RE.search(body):
            errors.append(f"a seção '{section}' ainda contém placeholder")

    requirements = sections.get("Requisitos de conclusão", "")
    req_items = [
        line
        for line in requirements.splitlines()
        if re.match(r"^\s*(?:\d+\.|[-*])\s+\S+", line)
    ]
    if "Requisitos de conclusão" in sections and len(req_items) < 1:
        errors.append("Requisitos de conclusão precisa de pelo menos um item listado")
    numbered_r = [
        line for line in req_items if re.search(r"\bR\d+\b", line, re.IGNORECASE)
    ]
    if req_items and not numbered_r:
        errors.append("cada requisito deve ter um id R1, R2, …")

    if "Fatias verticais" in sections:
        if not slices:
            errors.append("Fatias verticais precisa de pelo menos uma ### Fatia N: …")
        for name, body in slices:
            if not SLICE_HEADING_RE.match(name):
                errors.append(
                    f"fatia '{name}' deve usar o formato 'Fatia N: nome'"
                )
            if PLACEHOLDER_RE.search(name):
                errors.append(f"fatia '{name}' ainda contém placeholder no título")
            for field in SLICE_FIELDS:
                value = field_value(body, field)
                if value is None:
                    errors.append(f"{name}: falta o campo **{field}:**")
                elif is_placeholder_only(value) or PLACEHOLDER_RE.search(value):
                    errors.append(f"{name}: o campo **{field}:** está vazio ou com placeholder")
            test_value = field_value(body, "Teste ponta a ponta") or ""
            if test_value and not re.search(
                r"(teste|comando|passo|rodar|abrir|verificar|pnpm|python|curl|http)",
                test_value,
                re.IGNORECASE,
            ):
                errors.append(
                    f"{name}: **Teste ponta a ponta:** precisa descrever como testar o fluxo completo"
                )

    decisions = sections.get("Decisões", "")
    decision_items = [
        line
        for line in decisions.splitlines()
        if re.match(r"^\s*(?:\d+\.|[-*])\s+\S+", line)
    ]
    if "Decisões" in sections and len(decision_items) < 1:
        errors.append("Decisões precisa registrar pelo menos uma decisão")
    for line in decision_items:
        if not re.search(r"motivo", line, re.IGNORECASE):
            errors.append(f"decisão sem motivo explícito: {line.strip()}")

    commands = sections.get("Comandos de teste", "")
    if "Comandos de teste" in sections:
        command_lines = [
            line
            for line in commands.splitlines()
            if re.search(r"`[^`]+`|(?:pnpm|npm|yarn|python|pytest|curl)\b", line)
        ]
        if not command_lines:
            errors.append("Comandos de teste precisa listar pelo menos um comando real")

    # Só em specs/<feature>/: o desafio é temporário e some após a correção.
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
    valid_errors = validate_spec(valid)
    invalid_errors = validate_spec(invalid)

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
        leftover_errors = validate_spec(spec_copy)
        if not any("challenge.md" in error for error in leftover_errors):
            failed = True
            print("SELF-TEST FAIL: leftover challenge.md não foi detectado")
        else:
            print("SELF-TEST PASS: leftover challenge.md detectado")

        (feature / "challenge.md").unlink()
        cleaned_errors = validate_spec(spec_copy)
        if cleaned_errors:
            failed = True
            print("SELF-TEST FAIL: spec válido em specs/ foi rejeitado após apagar challenge.md")
            for error in cleaned_errors:
                print(f"- {error}")
        else:
            print("SELF-TEST PASS: spec válido em specs/ aceito após apagar challenge.md")

    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Valida specs/<feature>/spec.md da skill safe-spec."
    )
    parser.add_argument(
        "spec",
        nargs="?",
        help="Caminho para spec.md",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Roda o validador contra as fixtures da skill",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()
    if not args.spec:
        parser.error("informe o caminho de spec.md ou use --self-test")
    path = Path(args.spec)
    return print_result(path, validate_spec(path))


if __name__ == "__main__":
    sys.exit(main())
