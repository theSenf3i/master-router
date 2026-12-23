from __future__ import annotations

import ast
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "master-router" / "scripts"))
sys.path.insert(0, str(REPO_ROOT / "catalogo"))

import build_graph_html  # noqa: E402
import route_lookup  # noqa: E402


class TestMasterRouterSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.index = json.loads((REPO_ROOT / "catalogo" / "CATALOGO_INDEX.json").read_text(encoding="utf-8"))
        cls.graph = json.loads((REPO_ROOT / "catalogo" / "SKILL_GRAPH.json").read_text(encoding="utf-8"))
        cls.manifest = json.loads((REPO_ROOT / "manifests" / "installed-sources.json").read_text(encoding="utf-8"))
        cls.index_names = {e["name"] for e in cls.index["entries"]}
        cls.agent_names = {a["name"] for a in cls.index["agents"]}

    def _tracked_or_repo_files(self) -> list[Path]:
        files: set[Path] = set()
        for args in (["ls-files"], ["ls-files", "--others", "--exclude-standard"]):
            proc = subprocess.run(
                ["git", "-C", str(REPO_ROOT), *args],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            if proc.returncode == 0 and proc.stdout.strip():
                for line in proc.stdout.splitlines():
                    if line.strip():
                        files.add(REPO_ROOT / line.strip())
        if files:
            return sorted(files)
        return sorted(
            p
            for p in REPO_ROOT.rglob("*")
            if p.is_file()
            and ".git" not in p.parts
            and "Ferramentas" not in p.parts
            and p.name != ".local-exclude.json"
        )

    def test_zero_pii_zero_hardcoded_user_paths_and_zero_emojis(self) -> None:
        user_home_prefix = r"[A-Za-z]:[\\/]+Users[\\/]+"
        unix_home_prefix = r"/(?:Users|home)/[A-Za-z0-9._-]+"
        personal_gmail = r"[A-Za-z0-9._%+-]+@gmail\.com"
        forbidden_patterns = [
            re.compile(user_home_prefix, re.IGNORECASE),
            re.compile(unix_home_prefix, re.IGNORECASE),
            re.compile(personal_gmail, re.IGNORECASE),
        ]

        local_excl_file = REPO_ROOT / "catalogo" / ".local-exclude.json"
        if local_excl_file.is_file():
            cfg = json.loads(local_excl_file.read_text(encoding="utf-8"))
            for sk in cfg.get("skills", []):
                forbidden_patterns.append(re.compile(rf"\b{re.escape(sk)}\b", re.IGNORECASE))
            for pl in cfg.get("plugins", []):
                forbidden_patterns.append(re.compile(rf"\b{re.escape(pl)}\b", re.IGNORECASE))
            for pat in cfg.get("redact_patterns", []):
                forbidden_patterns.append(re.compile(re.escape(pat), re.IGNORECASE))

        emoji_re = re.compile(
            "["
            "\U0001F300-\U0001FAFF"
            "\U00002600-\U000027BF"
            "\U0001F1E6-\U0001F1FF"
            "]"
        )

        for path in self._tracked_or_repo_files():
            if not path.is_file() or path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".ico"}:
                continue
            rel = path.relative_to(REPO_ROOT).as_posix()
            text = path.read_text(encoding="utf-8")
            for pat in forbidden_patterns:
                if rel == "tests/test_master_router.py" and pat.pattern in (
                    user_home_prefix,
                    unix_home_prefix,
                    personal_gmail,
                ):
                    continue
                match = pat.search(text)
                self.assertIsNone(match, f"Forbidden PII/private pattern {pat.pattern!r} leaked in {rel}: {match}")

            emoji_hits = emoji_re.findall(text)
            self.assertEqual(emoji_hits, [], f"Emoji characters found in {rel}: {emoji_hits[:5]}")

    def test_portable_paths_and_runtime_resolution(self) -> None:
        for entry in self.index["entries"]:
            p = entry["path"]
            self.assertFalse(re.match(r"^[A-Za-z]:[\\/]", p), f"Non-portable Windows path in CATALOGO_INDEX: {p}")
        for node in self.graph["nodes"].values():
            p = node["path"]
            self.assertFalse(re.match(r"^[A-Za-z]:[\\/]", p), f"Non-portable Windows path in SKILL_GRAPH: {p}")

        resolved = route_lookup.resolve_runtime_path("~/.gemini/config/skills/master-router/SKILL.md")
        self.assertTrue(Path(resolved).is_absolute())
        self.assertIn(".gemini", resolved)

    def test_python_scripts_compile_cleanly(self) -> None:
        for rel in (
            "master-router/scripts/route_lookup.py",
            "catalogo/update_catalog.py",
            "catalogo/build_graph_html.py",
            "tests/test_master_router.py",
        ):
            src = (REPO_ROOT / rel).read_text(encoding="utf-8")
            ast.parse(src, filename=rel)

    def test_six_documented_pressure_scenarios_and_false_positive_guards(self) -> None:
        # S1: Tier 1 simple typo
        s1 = route_lookup.score_entries("corrigir um typo simples de 1 linha no botao de salvar", self.index)
        self.assertEqual(s1["tier"], 1)
        self.assertFalse(s1["council_and_team_required"])
        s1_names = {s["name"] for s in s1["domain_skills"]} | {s["name"] for s in s1["core_pipeline"]}
        self.assertNotIn("i-have-adhd", s1_names)
        self.assertNotIn("graphify", s1_names)

        # S2: Tier 2 FastAPI + Python + security + tests
        s2 = route_lookup.score_entries(
            "criar endpoint REST de autenticacao JWT em Python FastAPI com testes e revisao de seguranca",
            self.index,
        )
        self.assertEqual(s2["tier"], 2)
        s2_skills = {s["name"] for s in s2["domain_skills"]}
        self.assertIn("api-design", s2_skills)
        self.assertIn("security-review", s2_skills)
        self.assertTrue({"fastapi-review", "fastapi-patterns"} & s2_skills)
        self.assertIn("python-testing", s2_skills)

        # S3: Tier 3 platform architecture ('plataforma' must NOT trigger gamedev)
        s3 = route_lookup.score_entries(
            "projetar arquitetura completa do zero de uma plataforma multi-modulo com tradeoffs complexos e execucao em paralelo",
            self.index,
        )
        self.assertEqual(s3["tier"], 3)
        self.assertTrue(s3["council_and_team_required"])
        self.assertNotIn("gamedev", s3["matched_domains"])
        s3_core = {s["name"] for s in s3["core_pipeline"]}
        for expected_core in ("council", "blueprint", "subagent-driven-development", "gan-style-harness", "agent-self-evaluation"):
            self.assertIn(expected_core, s3_core)

        # S4: Godot 4 + 3D ('JoltPhysics' in Godot context must NOT pull cpp-gamedev)
        s4 = route_lookup.score_entries(
            "criar cidade 3D no Godot 4 com Terrain3D, JoltPhysics, ruas, predios e NPCs andando",
            self.index,
        )
        self.assertNotIn("cpp-gamedev", s4["matched_domains"])
        s4_skills = {s["name"] for s in s4["domain_skills"]}
        for expected_godot in ("modular-3d-assets", "godot-pro-stack", "router"):
            self.assertIn(expected_godot, s4_skills)
        self.assertNotIn("cpp-gamedev-stack", s4_skills)

        # S5: Animation + Manim (manim beats manim-video)
        s5 = route_lookup.score_entries(
            "fazer um reel explicativo 3D estilo zach-d-films e animacao matematica em manim",
            self.index,
        )
        s5_skills = [s["name"] for s in s5["domain_skills"]]
        self.assertIn("zach-d-films", s5_skills)
        self.assertIn("manim", s5_skills)
        if "manim-video" in s5_skills:
            self.assertLess(s5_skills.index("manim"), s5_skills.index("manim-video"))

        # S6: Add new tool
        s6 = route_lookup.score_entries(
            "quero instalar uma nova ferramenta desse repo github e colocar no catalogo",
            self.index,
        )
        self.assertEqual(s6["domain_skills"][0]["name"], "add-new-stuff")

        # Short bug report without 'bug'/'erro' still activates debug-fix
        s_bug = route_lookup.score_entries("quebrou o botao salvar no formulario", self.index)
        self.assertEqual(s_bug["tier"], 2)
        self.assertIn("debug-fix", s_bug["matched_domains"])

        # Newly added domain signals: Blender 3D & Emil UI polish
        s_blender = route_lookup.score_entries("modelar personagem no blender com rigging e materiais pbr", self.index)
        self.assertIn("blender-3d", s_blender["matched_domains"])
        self.assertIn("blender-director", {s["name"] for s in s_blender["domain_skills"]})

        s_emil = route_lookup.score_entries("polir microinteracao e spring animation sem layout shift na ui", self.index)
        self.assertIn("emil-design-eng", {s["name"] for s in s_emil["domain_skills"]})

    def test_godmode_agent_capacity_and_two_hop_traversal(self) -> None:
        gm = route_lookup.score_entries(
            "arquitetura completa seguranca security audit python fastapi react ui bug build fail",
            self.index,
            godmode=True,
        )
        self.assertEqual(gm["tier"], 3)
        self.assertGreater(len(gm["agents"]), 5, "Godmode must not truncate agents at 5 when >5 match")
        self.assertLessEqual(len(gm["agents"]), 8)
        self.assertTrue(all(s["read_mode"] == "full" for s in gm["domain_skills"]))
        self.assertTrue(all(s["read_mode"] == "full" for s in gm["core_pipeline"]))
        hop2_items = [s for s in gm["domain_skills"] if s.get("via_graph", "").startswith("hop2:")]
        self.assertGreaterEqual(len(hop2_items), 1, "Godmode must traverse Hop 2 edges")

    def test_graph_readme_svg_and_html_parity_and_security(self) -> None:
        nodes = self.graph["nodes"]
        edges = self.graph["edges"]
        for edge in edges:
            self.assertIn(edge["from"], nodes)
            self.assertIn(edge["to"], nodes)

        total = self.index["counts"]["total_invocable"]
        n_nodes = len(nodes)
        n_edges = len(edges)
        n_agents = self.index["counts"]["agents"]
        n_card = sum(1 for n in nodes.values() if n["read_mode"] == "card")
        n_full = n_nodes - n_card

        readme_pt = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        readme_en = (REPO_ROOT / "README.en.md").read_text(encoding="utf-8")
        self.assertIn("https://thesenf3i.github.io/master-router/", readme_pt)
        self.assertIn("https://thesenf3i.github.io/master-router/", readme_en)
        self.assertNotIn("https://thesenf3i.github.io/Patchbay-pro/", readme_pt)
        self.assertNotIn("https://thesenf3i.github.io/Patchbay-pro/", readme_en)
        self.assertIn(f"Itens_no_Catalogo-{total}-", readme_pt)
        self.assertIn(f"Grafo-{n_nodes}_nos_%7C_{n_edges}_conexoes-", readme_pt)
        self.assertIn(f"Catalog_Entries-{total}-", readme_en)
        self.assertIn(f"Graph-{n_nodes}_nodes_%7C_{n_edges}_edges-", readme_en)

        for svg_name in ("banner-dark.svg", "banner-light.svg"):
            svg_txt = (REPO_ROOT / "assets" / svg_name).read_text(encoding="utf-8")
            self.assertIn(f"{total} itens   |   {n_nodes} nos   |   {n_edges} conexoes   |   {n_agents} agentes", svg_txt)
            self.assertIn(f">{n_card} inline<", svg_txt)
            self.assertIn(f">{n_full} sob demanda<", svg_txt)

        html_txt = (REPO_ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn('http-equiv="Content-Security-Policy"', html_txt)
        self.assertIn("connect-src 'none'", html_txt)
        self.assertNotIn("innerHTML", html_txt)
        self.assertNotIn("document.write", html_txt)

        expected_payload = build_graph_html.build_payload()
        self.assertEqual(len(expected_payload["nodes"]), n_nodes)
        self.assertEqual(len(expected_payload["edges"]), n_edges)

    def test_documented_slash_commands_exist_in_catalog(self) -> None:
        slash_pat = re.compile(r"`/([a-z][a-z0-9_-]{1,45})(?:\s|`|\*)")
        placeholders = {"nome-da-skill", "skill-1", "skill-2", "skill-a", "skill-b", "skill-c", "comando"}
        docs = [
            REPO_ROOT / "GUIA_SKILLS_COMANDOS.md",
            REPO_ROOT / "README.md",
            REPO_ROOT / "README.en.md",
            REPO_ROOT / "master-router" / "SKILL.md",
            REPO_ROOT / "master-router" / "references" / "domain-routing-and-ties.md",
            REPO_ROOT / "master-router" / "references" / "pressure-scenarios.md",
            REPO_ROOT / "master-router" / "references" / "tiers-council-and-critique.md",
            *sorted((REPO_ROOT / "skills").rglob("*.md")),
        ]
        for doc in docs:
            rel = doc.relative_to(REPO_ROOT).as_posix()
            for lineno, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
                for m in slash_pat.finditer(line):
                    tok = m.group(1)
                    if tok.endswith("-") or tok in placeholders:
                        continue
                    self.assertTrue(
                        tok in self.index_names or tok in self.agent_names,
                        f"Non-existent skill/command '/{tok}' referenced in {rel}:{lineno}",
                    )


if __name__ == "__main__":
    unittest.main()
