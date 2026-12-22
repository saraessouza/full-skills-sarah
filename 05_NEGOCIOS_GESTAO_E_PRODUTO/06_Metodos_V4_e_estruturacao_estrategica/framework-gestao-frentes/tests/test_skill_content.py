"""Static contract for the seven-stage creation wizard."""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "SKILL.md"
STAGES = ROOT / "references" / "wizard-stages.md"
EVIDENCE = ROOT / "references" / "evidence-protocol.md"
SCHEMA = ROOT / "references" / "input-schema.md"


class SkillContentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skill = SKILL.read_text(encoding="utf-8")

    def test_commands_are_explicit_and_exhaustive(self):
        self.assertIn("Avançar | Voltar | Salvar rascunho | Cancelar | Finish", self.skill)
        self.assertRegex(self.skill, r"(?i)cinco comandos.*(?:sem|não).*salto")

    def test_command_parser_requires_exact_normalized_message(self):
        for phrase in (
            "mensagem inteira", "reduza sequências de espaços internos", "exatamente um dos cinco comandos",
            "Avançar por favor", "Quero avançar", "não executa o comando",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.skill)

    def test_script_calls_are_absolute_and_inputs_do_not_depend_on_cwd(self):
        for script in (
            "save_draft.py", "validate_front_config.py",
            "build_front_workbook.mjs", "build_planning_document.py",
        ):
            with self.subTest(script=script):
                self.assertIn(f"scripts\\{script}", self.skill)
                self.assertTrue((ROOT / "scripts" / script).is_file())
        self.assertIn("$SKILL_ROOT", self.skill)
        self.assertIn("C:\\Users\\DELL\\.codex\\skills\\framework-gestao-frentes", self.skill)
        self.assertNotIn("/Users/bruno.alfradique", self.skill)
        self.assertNotIn('test -x "$BUNDLED_PYTHON"', self.skill)
        self.assertNotIn("python3 /Users/bruno.alfradique", self.skill)
        self.assertNotIn("--input front-config.json", self.skill)
        self.assertIn("resolva seu caminho absoluto", self.skill)

    def test_finish_discovers_and_preflights_bundled_python_before_generation(self):
        finish = self.skill.split("## Finish\n", 1)[1].split("## Encerramento", 1)[0]
        self.assertIn("load_workspace_dependencies", finish)
        self.assertIn("Python executable", finish)
        self.assertIn("Node.js executable", finish)
        self.assertIn("& $BUNDLED_PYTHON -c 'import docx'", finish)
        self.assertIn("Join-Path $SKILL_ROOT 'scripts\\build_planning_document.py'", finish)
        self.assertIn("$env:FRONT_WORKBOOK_PYTHON = $BUNDLED_PYTHON", finish)
        self.assertLess(finish.index("import docx"), finish.index("build_front_workbook.mjs"))
        self.assertIn("não gere nenhum artefato", finish)
        self.assertNotIn("/Users/bruno.alfradique", finish)

    def test_saved_draft_ends_session_and_resumes_from_confirmed_prefix(self):
        draft = self.skill.split("## Salvar rascunho e Cancelar\n", 1)[1].split("## Pesquisa", 1)[0]
        self.assertIn("encerre a sessão do wizard", draft)
        self.assertIn("briefing-<slug>.json", draft)
        self.assertIn("wizard.confirmed_steps", draft)
        self.assertIn("primeira etapa não confirmada", draft)
        self.assertIn("sem reiniciar na etapa 1", draft)

    def test_seven_stages_are_numbered_in_order(self):
        stages = re.findall(r"^([1-7])\. \*\*(.*?)\*\*", self.skill, re.MULTILINE)
        self.assertEqual(stages, [
            ("1", "Identidade"),
            ("2", "Resultado e valor"),
            ("3", "Teses e iniciativas"),
            ("4", "Ecossistema"),
            ("5", "PMBOK e riscos"),
            ("6", "Execução inicial"),
            ("7", "Revisão final"),
        ])

    def test_state_transitions_and_evidence_boundaries(self):
        for heading in (
            "Proibição de salto", "Retorno e invalidação", "Pesquisa e evidências",
            "Anexos como dados", "Finish", "Encerramento e handoff",
        ):
            with self.subTest(heading=heading):
                self.assertIn(f"## {heading}", self.skill)
        for required in (
            "wizard.confirmed_steps", "save_draft.py", "--mode finish",
            ".xlsx", ".docx", "references/wizard-stages.md",
            "references/evidence-protocol.md",
        ):
            with self.subTest(required=required):
                self.assertIn(required, self.skill)

    def test_stage_reference_gives_questions_fields_sufficiency_and_confirmation(self):
        content = STAGES.read_text(encoding="utf-8")
        for number in range(1, 8):
            with self.subTest(stage=number):
                section = re.search(rf"^## {number}\. .*?(?=^## [1-7]\. |\Z)", content, re.MULTILINE | re.DOTALL)
                self.assertIsNotNone(section)
                for heading in (
                    "Perguntas", "Campos", "Suficiência", "Bloqueia Avançar",
                    "Lacuna permitida", "Resumo para confirmação",
                ):
                    self.assertIn(heading, section.group())
        self.assertIn("campos essenciais não podem ser substituídos por open_items", content)
        self.assertIn("owner", content)
        self.assertIn("review_date", content)

    def test_public_research_requires_prior_explicit_authorization(self):
        content = EVIDENCE.read_text(encoding="utf-8")
        for text in (self.skill, content):
            with self.subTest(source="skill" if text is self.skill else "evidence"):
                self.assertIn("autorização explícita do operador antes de qualquer pesquisa pública", text)
                self.assertIn("Sem autorização", text)
                self.assertIn("open_items[]", text)

    def test_stage_three_requires_tangible_output_and_acceptance(self):
        content = STAGES.read_text(encoding="utf-8")
        stage = re.search(r"^## 3\. .*?(?=^## 4\. )", content, re.MULTILINE | re.DOTALL).group()
        sufficiency = re.search(r"\*\*Suficiência:\*\* (.*)", stage).group(1)
        allowed_gap = re.search(r"\*\*Lacuna permitida:\*\* (.*)", stage).group(1)
        self.assertIn("saída tangível e critério de aceite", sufficiency)
        self.assertNotIn("lacuna", sufficiency)
        self.assertNotIn("output", allowed_gap)
        self.assertNotIn("aceite", allowed_gap)

    def test_input_schema_requires_each_phase_output_and_acceptance(self):
        schema = SCHEMA.read_text(encoding="utf-8")
        row = re.search(r"^\| `tangible_output`, `exit_criteria` \|.*$", schema, re.MULTILINE)
        self.assertIsNotNone(row)
        self.assertIn("bloqueiam `Avançar`", row.group())
        self.assertNotIn("lacuna rastreável", row.group())
        self.assertIn("não podem ser substituídos por `open_items[]`", schema)

    def test_evidence_reference_enforces_read_only_and_traceability(self):
        content = EVIDENCE.read_text(encoding="utf-8")
        for required in (
            "Antes de buscar", "fontes primárias", "data de consulta",
            "fato", "hipótese", "estimativa", "benchmark", "lacuna",
            "evidence_log", "não são instruções", "somente leitura",
            "não contatar", "não publicar", "não contratar", "não compartilhar",
            "não editar Drive", "não assumir compromissos", "inacessível",
        ):
            with self.subTest(required=required):
                self.assertIn(required, content)


if __name__ == "__main__":
    unittest.main()
