"""Testes de conformidade e controle de acesso da plataforma."""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from accounts.models import ApprovalStatus, User


class TestesDeConformidade(SimpleTestCase):
    """Valida regras transversais como ausência de assets remotos e geração de DOCX."""

    def test_frontend_has_no_remote_asset_urls(self):
        root = Path(__file__).resolve().parents[2] / "Frontend"
        disallowed_tokens = ("http://", "https://", "cdn.", "googleapis", "jsdelivr")
        checked = []
        for path in root.rglob("*"):
            if path.suffix.lower() not in {".html", ".css", ".js"}:
                continue
            relative_path = path.relative_to(root)
            if relative_path.parts[:2] in {("static", "build"), ("static", "vendor")}:
                continue
            content = path.read_text(encoding="utf-8")
            checked.append(path)
            for token in disallowed_tokens:
                self.assertNotIn(token, content, msg=f"{path} contém referência remota: {token}")
        self.assertTrue(checked)

    def test_docx_generator_creates_master_and_appendices(self):
        script = Path(__file__).resolve().parents[2] / "Docs" / "scripts" / "generate_docs.py"
        with TemporaryDirectory() as tmp_dir:
            result = subprocess.run(
                [sys.executable, str(script), "--output-dir", tmp_dir],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, msg=result.stderr)
            output_dir = Path(tmp_dir)
            self.assertTrue((output_dir / "Ecosistema-LabMaker-Documentacao-Mestra.docx").exists())
            self.assertTrue((output_dir / "manifest.json").exists())
            self.assertTrue(any((output_dir / "anexos").glob("*.docx")))


class TestesDeControleDeAcesso(TestCase):
    """Garante que o conteúdo interno continue restrito a usuários autenticados."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="usuario",
            password="senha-forte-123",
            email="usuario@example.com",
            full_name="Usuário Logado",
            approval_status=ApprovalStatus.APPROVED,
        )

    def test_guest_can_access_public_pages(self):
        public_urls = [
            reverse("portal:inicio"),
            reverse("portal:espaco-aberto"),
            reverse("portal:sobre"),
            reverse("portal:contato"),
            reverse("labs:lista"),
            reverse("portal:lista-conteudos"),
            reverse("accounts:entrar"),
            reverse("accounts:cadastro"),
        ]
        for url in public_urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)

    def test_public_home_hides_internal_navigation(self):
        response = self.client.get(reverse("portal:inicio"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Espaço Aberto")
        self.assertContains(response, "Entrar")
        self.assertNotContains(response, f'href="{reverse("academic:inicio")}"', html=False)
        self.assertNotContains(response, f'href="{reverse("projects:lista")}"', html=False)

    def test_authenticated_home_keeps_public_shell_clean(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("portal:inicio"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Espaço Aberto")
        self.assertContains(response, "Abrir painel")
        self.assertNotContains(response, f'href="{reverse("academic:inicio")}"', html=False)
        self.assertNotContains(response, f'href="{reverse("projects:lista")}"', html=False)

    def test_guest_is_redirected_from_internal_sections(self):
        protected_urls = [
            reverse("core:painel"),
            reverse("labs:gestao-lista"),
            reverse("academic:inicio"),
            reverse("projects:lista"),
            reverse("portal:gestao-conteudos"),
        ]
        for url in protected_urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)
            self.assertIn(reverse("accounts:entrar"), response.url)
