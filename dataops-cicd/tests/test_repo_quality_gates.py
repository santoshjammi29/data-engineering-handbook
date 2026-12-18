"""
Repository Quality Gate Tests:
Python AST, YAML, JSON/XML/SQLPROJ, Markdown Links, Asset Links, Mermaid, Secret Hygiene,
Pipeline Template Validity, 5-Environment Parity, Duplicate Detection, and README/Manifest Drift Prevention.
"""

from __future__ import annotations

import ast
import hashlib
import json
import re
import shutil
import subprocess
import sys
try:
    import tomllib
except ImportError:  # Python < 3.11 fallback
    tomllib = None
import xml.etree.ElementTree as ET
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

EXCLUDED_DIRS = {".git", ".pytest_cache", ".venv", "node_modules", "__pycache__"}


def _iter_files(base_dir: Path, suffixes: tuple[str, ...]) -> list[Path]:
    matched = []
    for path in sorted(base_dir.rglob("*")):
        if not path.is_file():
            continue
        if any(part in EXCLUDED_DIRS for part in path.parts):
            continue
        if path.suffix.lower() in suffixes:
            matched.append(path)
    return matched


def _load_yaml(path: Path, helper_python: Path | None = None):
    try:
        import yaml
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except ImportError:
        if helper_python is None:
            raise
        proc = subprocess.run(
            [str(helper_python), "-c", "import sys, json, yaml; print(json.dumps(yaml.safe_load(open(sys.argv[1], encoding='utf-8'))))", str(path)],
            capture_output=True,
            text=True,
            check=True,
        )
        return json.loads(proc.stdout)


def _find_yaml_python(base_dir: Path) -> Path | None:
    try:
        import yaml  # noqa: F401
        return Path(sys.executable)
    except ImportError:
        candidate_pythons = [
            base_dir / ".venv" / "bin" / "python",
            base_dir.parent / "databricks-handbook" / ".venv" / "bin" / "python",
        ]
        return next((p for p in candidate_pythons if p.exists()), None)


def test_python_ast_syntax(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    py_files = _iter_files(base_dir, (".py",))
    assert py_files, "Expected Python files in repository"
    errors = []
    for path in py_files:
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as exc:
            errors.append(f"{path.relative_to(base_dir)}: {exc}")
    assert not errors, "Python AST syntax errors:\n" + "\n".join(errors)


def test_yaml_syntax(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    yaml_files = _iter_files(base_dir, (".yml", ".yaml"))
    assert yaml_files, "Expected YAML files in repository"

    try:
        import yaml
    except ImportError:
        yaml = None

    if yaml is not None:
        errors = []
        for path in yaml_files:
            try:
                yaml.safe_load(path.read_text(encoding="utf-8"))
            except yaml.YAMLError as exc:
                errors.append(f"{path.relative_to(base_dir)}: {exc}")
        assert not errors, "YAML parse errors:\n" + "\n".join(errors)
        return

    helper_python = _find_yaml_python(base_dir)
    if helper_python is None:
        raise RuntimeError(
            "pyyaml is required for test_yaml_syntax. Install dependencies via `pip install -r requirements.txt`."
        )

    checker_code = (
        "import sys, yaml; "
        "[yaml.safe_load(open(f, encoding='utf-8')) for f in sys.argv[1:]]"
    )
    proc = subprocess.run(
        [str(helper_python), "-c", checker_code, *[str(p) for p in yaml_files]],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"YAML parse failure ({sys.executable} -> {helper_python}):\n{proc.stderr}"


def test_json_and_xml_syntax(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    json_files = _iter_files(base_dir, (".json",))
    xml_files = _iter_files(base_dir, (".xml", ".sqlproj"))
    assert json_files, "Expected JSON files in repository"
    assert xml_files, "Expected XML/.sqlproj files in repository"

    errors = []
    for path in json_files:
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{path.relative_to(base_dir)}: {exc}")

    for path in xml_files:
        try:
            ET.fromstring(path.read_text(encoding="utf-8"))
        except ET.ParseError as exc:
            errors.append(f"{path.relative_to(base_dir)}: {exc}")

    assert not errors, "JSON/XML parse errors:\n" + "\n".join(errors)


def test_markdown_relative_links_and_assets(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    link_pattern = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
    html_img_pattern = re.compile(r'<img\s+[^>]*src=["\']([^"\']+)["\']', re.IGNORECASE)
    fenced_code_pattern = re.compile(r"```[\s\S]*?```")
    inline_code_pattern = re.compile(r"`[^`\n]+`")

    broken = []
    for md_path in _iter_files(base_dir, (".md",)):
        rel = md_path.relative_to(base_dir)
        if ".agents" in rel.parts or ("docs" in rel.parts and "archive" in rel.parts):
            continue
        text = md_path.read_text(encoding="utf-8")
        cleaned = inline_code_pattern.sub("", fenced_code_pattern.sub("", text))

        for match in link_pattern.finditer(cleaned):
            raw_target = match.group(1).strip().split()[0]
            if raw_target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path_part = raw_target.split("#", 1)[0]
            if not path_part:
                continue
            resolved = (md_path.parent / path_part).resolve()
            if not resolved.exists():
                broken.append(f"{rel} -> {raw_target}")

        for match in html_img_pattern.finditer(cleaned):
            img_target = match.group(1).strip()
            if img_target.startswith(("http://", "https://", "data:")):
                continue
            resolved = (md_path.parent / img_target).resolve()
            if not resolved.exists():
                broken.append(f"{rel} <img src> -> {img_target}")

    assert not broken, "Broken Markdown/asset relative links:\n" + "\n".join(broken)


def test_markdown_heading_anchors_in_architectures_and_docs(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    link_pattern = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
    fenced_code_pattern = re.compile(r"```[\s\S]*?```")
    inline_code_pattern = re.compile(r"`[^`\n]+`")

    def _gh_slug(heading: str) -> str:
        s = heading.strip().lower()
        s = re.sub(r"[^\w\s-]", "", s)
        return s.replace(" ", "-")

    anchors_cache: dict[Path, set[str]] = {}
    for md_path in _iter_files(base_dir, (".md",)):
        text = fenced_code_pattern.sub("", md_path.read_text(encoding="utf-8", errors="ignore"))
        heading_slugs = {
            _gh_slug(m.group(1))
            for m in re.finditer(r"^#{1,6}\s+(.+)$", text, re.MULTILINE)
        }
        html_ids = {
            m.group(1).strip().lower()
            for m in re.finditer(r'\bid=["\']([^"\']+)["\']', text, re.IGNORECASE)
        }
        anchors_cache[md_path.resolve()] = heading_slugs | html_ids

    broken = []
    for folder in ("reference/architectures", "docs"):
        for md_path in sorted((base_dir / folder).rglob("*.md")):
            if "archive" in md_path.parts:
                continue
            cleaned = inline_code_pattern.sub("", fenced_code_pattern.sub("", md_path.read_text(encoding="utf-8")))
            for match in link_pattern.finditer(cleaned):
                raw_target = match.group(1).strip().split()[0]
                if raw_target.startswith(("http://", "https://", "mailto:")):
                    continue
                part, _, frag = raw_target.partition("#")
                if not frag:
                    continue
                target = md_path.resolve() if not part else (md_path.parent / part).resolve()
                if target.is_file() and target.suffix.lower() == ".md":
                    if frag not in anchors_cache.get(target, set()):
                        broken.append(f"{md_path.relative_to(base_dir)} -> {raw_target}")

    assert not broken, "Broken heading anchors in architectures/docs:\n" + "\n".join(broken)


def test_mermaid_parser_rules(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    mermaid_block_pattern = re.compile(r"```mermaid\n([\s\S]*?)```")
    edge_label_pattern = re.compile(r"-->\|([^|]+)\|")

    violations = []
    for md_path in _iter_files(base_dir, (".md",)):
        rel = md_path.relative_to(base_dir)
        if ".agents" in rel.parts or ("docs" in rel.parts and "archive" in rel.parts):
            continue
        text = md_path.read_text(encoding="utf-8")
        for idx, block_match in enumerate(mermaid_block_pattern.finditer(text), start=1):
            block = block_match.group(1)
            is_sequence = "sequenceDiagram" in block
            for line in block.splitlines():
                stripped = line.strip()
                for edge_match in edge_label_pattern.finditer(line):
                    label = edge_match.group(1).strip()
                    is_quoted = label.startswith('"') and label.endswith('"')
                    if not is_quoted:
                        if "(" in label or ")" in label:
                            violations.append(
                                f"{rel} (diagram #{idx}): unquoted parentheses in link label: {stripped}"
                            )
                        if "<" in label or ">" in label:
                            violations.append(
                                f"{rel} (diagram #{idx}): raw comparison operator in link label: {stripped}"
                            )
                if is_sequence and stripped.startswith("Note ") and ";" in stripped:
                    violations.append(
                        f"{rel} (diagram #{idx}): semicolon in sequenceDiagram Note: {stripped}"
                    )

    assert not violations, "Mermaid parser rule violations:\n" + "\n".join(violations)


def test_secret_hygiene_and_gitleaks_config(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    gitleaks_cfg = base_dir / ".gitleaks.toml"
    assert gitleaks_cfg.exists(), "Missing .gitleaks.toml"
    gitleaks_text = gitleaks_cfg.read_text(encoding="utf-8")
    if tomllib is not None:
        parsed_toml = tomllib.loads(gitleaks_text)
        assert "allowlist" in parsed_toml and "rules" in parsed_toml, ".gitleaks.toml missing rules/allowlist"
    else:
        assert "[allowlist]" in gitleaks_text and "[[rules]]" in gitleaks_text, ".gitleaks.toml missing rules/allowlist"

    secret_patterns = {
        "private_key": re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----"),
        "azure_sas_token": re.compile(r"[?&]sig=[A-Za-z0-9%+/=]{20,}"),
        "aws_access_key": re.compile(r"AKIA[0-9A-Z]{16}"),
        "github_pat": re.compile(r"ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{22,}"),
        "hardcoded_client_secret": re.compile(
            r"client_secret\s*[:=]\s*[\"'][A-Za-z0-9~._-]{25,}[\"']"
        ),
    }
    binary_suffixes = {".webp", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".pdf", ".ico"}

    findings = []
    for path in sorted(base_dir.rglob("*")):
        if not path.is_file():
            continue
        if any(part in EXCLUDED_DIRS for part in path.parts):
            continue
        if path.suffix.lower() in binary_suffixes:
            continue
        rel = path.relative_to(base_dir)
        text = path.read_text(encoding="utf-8", errors="ignore")
        for rule_name, rx in secret_patterns.items():
            for match in rx.finditer(text):
                findings.append(f"{rel} [{rule_name}]: {match.group(0)[:40]}...")

    assert not findings, "Potential secret hygiene violations:\n" + "\n".join(findings)


def test_pipeline_template_references_and_types(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    helper_python = _find_yaml_python(base_dir)
    assert helper_python is not None, "PyYAML environment required to inspect pipeline templates"

    pipelines_dir = base_dir / "projects" / "enterprise-azure-data-platform-devops" / "pipelines"
    master = pipelines_dir / "azure-pipelines-master.yml"
    assert master.exists()

    # 1. Verify every `template:` reference inside pipelines/ resolves to an existing YAML file
    tpl_rx = re.compile(r"^\s*(?:-\s*)?template:\s+([^\n#]+)", re.MULTILINE)
    missing_refs = []
    referenced_files = set()
    for yml_path in sorted(pipelines_dir.rglob("*.yml")):
        text = yml_path.read_text(encoding="utf-8")
        for match in tpl_rx.finditer(text):
            raw_ref = match.group(1).strip().strip("'\"")
            if "${{" in raw_ref:
                # Parameterized env variable template: validate all 5 environments exist
                for env in ["dev", "test", "sit", "uat", "prod"]:
                    resolved_env = (yml_path.parent / raw_ref.replace("${{ parameters.environmentName }}", env)).resolve()
                    if not resolved_env.exists():
                        missing_refs.append(f"{yml_path.relative_to(base_dir)} -> {resolved_env}")
                    else:
                        referenced_files.add(resolved_env)
                continue
            resolved = (yml_path.parent / raw_ref).resolve()
            if not resolved.exists():
                missing_refs.append(f"{yml_path.relative_to(base_dir)} -> {raw_ref}")
            else:
                referenced_files.add(resolved)

    assert not missing_refs, "Broken Azure Pipelines template references:\n" + "\n".join(missing_refs)

    # 2. Verify every template in stages/, jobs/, steps/, variables/ has valid root section & is referenced
    for subdir, expected_key in [
        ("templates/stages", "stages"),
        ("templates/jobs", "jobs"),
        ("templates/steps", "steps"),
        ("variables", "variables"),
    ]:
        for yml_path in sorted((pipelines_dir / subdir).rglob("*.yml")):
            parsed = _load_yaml(yml_path, helper_python)
            assert isinstance(parsed, dict) and expected_key in parsed, (
                f"{yml_path.relative_to(base_dir)} must define top-level '{expected_key}:'"
            )
            assert yml_path.resolve() in referenced_files, (
                f"Unreferenced pipeline template: {yml_path.relative_to(base_dir)}"
            )


def test_five_environment_parity(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    helper_python = _find_yaml_python(base_dir)
    flagship = base_dir / "projects" / "enterprise-azure-data-platform-devops"
    envs = ["dev", "test", "sit", "uat", "prod"]

    dab = _load_yaml(flagship / "databricks-fabric" / "databricks.yml", helper_python)
    fabric = json.loads((flagship / "databricks-fabric" / "fabric-workspace-config.json").read_text(encoding="utf-8"))
    powerbi = json.loads((flagship / "databricks-fabric" / "powerbi-deployment-config.json").read_text(encoding="utf-8"))

    for env in envs:
        assert (flagship / "pipelines" / "variables" / "environments" / f"{env}.yml").exists(), f"Missing pipeline var {env}.yml"
        assert (flagship / "infra" / "terraform" / "environments" / f"{env}.tfvars").exists(), f"Missing {env}.tfvars"
        assert (flagship / "adf" / "parameters" / f"{env}.parameters.json").exists(), f"Missing ADF {env}.parameters.json"
        assert (flagship / "sql" / "EnterpriseBankingDwh" / "PublishProfiles" / f"{env}.publish.xml").exists(), f"Missing SQL {env}.publish.xml"
        assert (flagship / "logicapps" / "consumption" / f"parameters.{env}.json").exists(), f"Missing LogicApp {env} params"
        assert env in dab["targets"], f"databricks.yml missing target {env}"
        assert env in fabric["stages"], f"fabric-workspace-config.json missing stage {env}"
        assert env in powerbi["environments"], f"powerbi-deployment-config.json missing env {env}"


def test_no_duplicate_content_files(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    seen_hashes: dict[str, Path] = {}
    duplicates = []
    for path in _iter_files(base_dir, (".md", ".yml", ".yaml", ".py")):
        rel = path.relative_to(base_dir)
        if path.stat().st_size < 150:
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest in seen_hashes:
            duplicates.append(f"{rel} duplicates {seen_hashes[digest].relative_to(base_dir)}")
        else:
            seen_hashes[digest] = path
    assert not duplicates, "Duplicate non-trivial files detected:\n" + "\n".join(duplicates)


def test_readme_and_manifest_drift_prevention(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    readme = (base_dir / "README.md").read_text(encoding="utf-8")
    readme_lines = readme.splitlines()
    assert len(readme_lines) <= 120, f"README.md must stay <= 120 lines (got {len(readme_lines)})"
    for expected_index in ["modules/README.md", "exercises/README.md", "curriculum/README.md", "runbooks/README.md", "architectures/README.md", "interview/README.md"]:
        assert expected_index in readme, f"README.md missing link to {expected_index}"

    modules_idx = (base_dir / "modules" / "README.md").read_text(encoding="utf-8")
    for mod_dir in sorted((base_dir / "modules").iterdir()):
        if mod_dir.is_dir():
            assert f"{mod_dir.name}/README.md" in modules_idx, f"modules/README.md missing link to {mod_dir.name}"

    exercises_idx = (base_dir / "exercises" / "README.md").read_text(encoding="utf-8")
    for lab in sorted((base_dir / "exercises").glob("lab_*.md")):
        assert lab.name in exercises_idx, f"exercises/README.md missing link to {lab.name}"

    manifest = json.loads((base_dir / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["entry_count"] == len(manifest["entries"]), "manifest.json entry_count mismatch"
    for entry in manifest["entries"]:
        rel = entry["relative_path"]
        assert (base_dir / rel).exists(), f"manifest.json broken relative_path: {rel}"

    versions_file = base_dir / "versions.json"
    assert versions_file.exists(), "Missing versions.json SSOT"
    versions = json.loads(versions_file.read_text(encoding="utf-8"))
    assert "toolchain" in versions and "azure_devops_tasks" in versions

    if str(base_dir) not in sys.path:
        sys.path.insert(0, str(base_dir))
    from scripts.sync_manifest_and_indexes import sync
    drifted = sync(base_dir, write=False)
    assert not drifted, f"Generated index drift detected: {drifted}"


def test_optional_external_cli_validations(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    tf_bin = shutil.which("terraform")
    if tf_bin:
        tf_dir = base_dir / "projects" / "enterprise-azure-data-platform-devops" / "infra" / "terraform"
        proc = subprocess.run([tf_bin, "fmt", "-check", "-recursive"], cwd=tf_dir, capture_output=True, text=True, check=False)
        assert proc.returncode == 0, f"terraform fmt failed:\n{proc.stderr}"

    pwsh_bin = shutil.which("pwsh")
    if pwsh_bin:
        for ps1 in _iter_files(base_dir, (".ps1",)):
            proc = subprocess.run(
                [
                    pwsh_bin,
                    "-NoProfile",
                    "-Command",
                    f"$tokens = $null; $errors = $null; [System.Management.Automation.Language.Parser]::ParseFile('{ps1}', [ref]$tokens, [ref]$errors) | Out-Null; if ($errors) {{ Write-Error ($errors | Out-String); exit 1 }}",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            assert proc.returncode == 0, f"PowerShell parse error in {ps1}: {proc.stderr}"


def test_org_banned_paths_and_filenames(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    banned_dirs = {
        ".devcontainer",
        "spark-warehouse",
        "metastore_db",
        "labs",
        "datasets",
        "sample_data",
        ".ipynb_checkpoints",
    }
    banned_filenames = {
        "dockerfile",
        "docker-compose.yml",
        "docker-compose.yaml",
        "compose.yml",
        "compose.yaml",
        "derby.log",
    }
    violations = []
    for path in sorted(base_dir.rglob("*")):
        if any(part in EXCLUDED_DIRS for part in path.parts):
            continue
        rel = path.relative_to(base_dir)
        if path.is_dir() and path.name in banned_dirs:
            violations.append(f"Banned directory present: {rel}/")
        elif path.is_file() and path.name.lower() in banned_filenames:
            violations.append(f"Banned file present: {rel}")

    assert not violations, "Organization CI banned paths found:\n" + "\n".join(violations)


def test_versions_json_drift_prevention(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    helper_python = _find_yaml_python(base_dir)
    versions = json.loads((base_dir / "versions.json").read_text(encoding="utf-8"))
    tc = versions["toolchain"]

    common = _load_yaml(
        base_dir / "projects" / "enterprise-azure-data-platform-devops" / "pipelines" / "variables" / "common.yml",
        helper_python,
    )
    common_vars = {item["name"]: str(item["value"]) for item in common["variables"]}
    assert common_vars["terraformVersion"] == tc["terraform_cli"]
    assert common_vars["dotnetSdkVersion"] == tc["dotnet_sdk"]
    assert common_vars["sqlPackageVersion"] == tc["sqlpackage"]
    assert common_vars["nodeVersion"] == tc["nodejs_lts"]
    assert common_vars["gitleaksVersion"] == tc["gitleaks"]
    assert common_vars["vmImageName"] == tc["vm_image"]

    backend_tf = (base_dir / "projects" / "enterprise-azure-data-platform-devops" / "infra" / "terraform" / "backend.tf").read_text(encoding="utf-8")
    assert tc["azurerm_provider"] in backend_tf
    assert "use_azuread_auth = true" in backend_tf

    for sqlproj in _iter_files(base_dir, (".sqlproj",)):
        txt = sqlproj.read_text(encoding="utf-8")
        assert tc["microsoft_build_sql"] in txt, f"{sqlproj} drifted from Microsoft.Build.Sql {tc['microsoft_build_sql']}"


def test_all_yaml_templates_and_parameters(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    helper_python = _find_yaml_python(base_dir)
    expr_rx = re.compile(r"\$\{\{([^}]+)\}\}")
    param_rx = re.compile(r"\bparameters\.([A-Za-z0-9_]+)")
    tpl_rx = re.compile(r"^\s*(?:-\s*)?(?:template|extends):\s*([^\n#]+)", re.MULTILINE)

    errors = []
    for yml_path in _iter_files(base_dir, (".yml", ".yaml")):
        text = yml_path.read_text(encoding="utf-8")
        data = _load_yaml(yml_path, helper_python)
        for m in tpl_rx.finditer(text):
            ref = m.group(1).strip().strip("'\"")
            if ref and "${{" not in ref and not ref.startswith("{"):
                target = (yml_path.parent / ref).resolve()
                if not target.exists():
                    errors.append(f"Broken template ref in {yml_path.relative_to(base_dir)}: {ref}")
        if isinstance(data, dict) and isinstance(data.get("parameters"), list):
            declared = {p["name"] for p in data["parameters"] if isinstance(p, dict) and "name" in p}
            used = {
                pm.group(1)
                for em in expr_rx.finditer(text)
                for pm in param_rx.finditer(em.group(1))
            }
            undeclared = used - declared
            unused = declared - used
            if undeclared:
                errors.append(f"Undeclared parameters in {yml_path.relative_to(base_dir)}: {sorted(undeclared)}")
            if unused:
                errors.append(f"Unused parameters in {yml_path.relative_to(base_dir)}: {sorted(unused)}")
    assert not errors, "YAML template/parameter errors:\n" + "\n".join(errors)


def test_security_gates_never_fake_green(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    gated_templates = [
        "projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-sonarqube-scan.yml",
        "projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-fortify-scan.yml",
        "projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-checkmarx-scan.yml",
        "projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-snyk-scan.yml",
        "projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-iac-policy-scan.yml",
        "modules/15_ansible_configuration_management_and_automation/azure-pipelines-ansible.yml",
        "projects/enterprise-azure-data-platform-devops/pipelines/templates/adf-deploy.yml",
        "projects/enterprise-azure-data-platform-devops/pipelines/templates/logicapps-deploy.yml",
        "projects/enterprise-azure-data-platform-devops/pipelines/templates/databricks-fabric-deploy.yml",
        "projects/enterprise-azure-data-platform-devops/pipelines/templates/powerbi-deploy.yml",
        "projects/enterprise-azure-data-platform-devops/pipelines/templates/rollback-orchestration.yml",
    ]
    for rel in gated_templates:
        text = (base_dir / rel).read_text(encoding="utf-8")
        assert "##vso[task.complete result=Skipped;]" in text, (
            f"{rel} must emit Skipped status when disabled (never fake green pass)"
        )
