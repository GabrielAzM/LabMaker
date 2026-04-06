"""Comando para estruturar a base inicial do Ecossistema-LabMaker."""

import os
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.template.defaultfilters import slugify
from django.utils import timezone

from academic.models import ClassGroup, ClassStatus, Formation, Session, Track
from accounts.models import ApprovalStatus, PlatformRole, RoleAssignment, User
from labs.models import Lab
from portal.models import Announcement, AnnouncementCategory
from projects.models import Project, ProjectMembership, ProjectStatus


class Command(BaseCommand):
    """Cria laboratórios base, conteúdo de demonstração e o admin inicial."""

    help = "Cria a base inicial do Ecossistema-LabMaker com 15 laboratórios e conteúdo demo."

    def add_arguments(self, parser):
        """Permite escolher se o bootstrap incluirá conteúdo demonstrativo."""

        parser.add_argument(
            "--with-demo-content",
            action="store_true",
            help="Cria formações, sessões, anúncios e projetos de demonstração.",
        )

    def handle(self, *args, **options):
        """Executa a criação das unidades base e do material inicial do sistema."""

        regions = [
            "Brasília",
            "Ceilândia",
            "Taguatinga",
            "Sobradinho",
            "Gama",
            "Planaltina",
            "Samambaia",
            "Recanto das Emas",
            "Guará",
            "Riacho Fundo",
            "Santa Maria",
            "São Sebastião",
            "Paranoá",
            "Brazlândia",
            "Núcleo Bandeirante",
        ]

        labs = []
        for index, region in enumerate(regions, start=1):
            lab, _ = Lab.objects.update_or_create(
                slug=slugify(f"labmaker-{region}"),
                defaults={
                    "name": f"Laboratório Maker {index:02d} - {region}",
                    "region": region,
                    "summary": f"Unidade maker voltada à formação, divulgação e prototipação em {region}.",
                    "description": (
                        f"O Laboratório Maker de {region} integra o ecossistema centralizado do "
                        "LabMaker e serve como base para oficinas, trilhas e projetos colaborativos."
                    ),
                    "location": f"DF • {region}",
                    "contact_email": f"{slugify(region)}@labmaker.local",
                    "is_active": True,
                    "is_featured": index <= 6,
                },
            )
            labs.append(lab)

        admin_user = self.garantir_admin_plataforma()

        if options["with_demo_content"] and labs:
            lab = labs[0]
            track, _ = Track.objects.get_or_create(
                slug="fabricacao-digital-introdutoria",
                defaults={
                    "lab": lab,
                    "title": "Fabricação Digital Introdutória",
                    "summary": "Trilha base para ambientação maker, segurança e fabricação digital.",
                    "description": "Sequência de encontros introdutórios para novos participantes.",
                    "is_published": True,
                },
            )
            formation, _ = Formation.objects.get_or_create(
                slug="oficina-de-prototipacao-maker",
                defaults={
                    "lab": lab,
                    "track": track,
                    "title": "Oficina de Prototipação Maker",
                    "summary": "Formação inicial para construção de protótipos e trabalho colaborativo.",
                    "description": (
                        "Percurso introdutório com foco em cultura maker, documentação de projeto "
                        "e uso inicial do laboratório."
                    ),
                    "workload_hours": 20,
                    "is_featured": True,
                    "is_published": True,
                },
            )
            start = timezone.now() + timedelta(days=7)
            class_group, _ = ClassGroup.objects.get_or_create(
                code="LM-DF-001",
                defaults={
                    "formation": formation,
                    "lab": lab,
                    "cohort_name": "Turma Piloto DF",
                    "room": "Espaço Maker Principal",
                    "starts_at": start,
                    "ends_at": start + timedelta(days=14),
                    "enrollment_limit": 25,
                    "waiting_list_enabled": True,
                    "status": ClassStatus.OPEN,
                },
            )
            for offset, title in enumerate(
                [
                    "Boas-vindas e segurança do espaço",
                    "Mapeamento de desafios e ideação",
                    "Protótipo inicial e documentação",
                ],
                start=1,
            ):
                session_start = start + timedelta(days=offset * 2)
                session, _ = Session.objects.get_or_create(
                    class_group=class_group,
                    title=title,
                    defaults={
                        "summary": "Sessão prática da trilha introdutória.",
                        "starts_at": session_start,
                        "ends_at": session_start + timedelta(hours=3),
                        "location": "Sala Maker 1",
                    },
                )
                if admin_user:
                    session.instructors.add(admin_user)

            Announcement.objects.get_or_create(
                slug="chamada-de-abertura-do-ecossistema",
                defaults={
                    "lab": lab,
                    "title": "Chamada de abertura do Ecossistema-LabMaker",
                    "summary": "Publicação inicial para ativação do portal e do fluxo de inscrições.",
                    "body": (
                        "Este anúncio inicial apresenta o ambiente público, as trilhas acadêmicas "
                        "e o fluxo de cadastro com aprovação."
                    ),
                    "category": AnnouncementCategory.PUBLIC_CALL,
                    "is_published": True,
                    "is_featured": True,
                    "published_at": timezone.now(),
                },
            )

            if admin_user:
                project, _ = Project.objects.get_or_create(
                    slug="projeto-piloto-de-documentacao-maker",
                    defaults={
                        "lab": lab,
                        "coordinator": admin_user,
                        "title": "Projeto Piloto de Documentação Maker",
                        "summary": "Projeto inicial voltado à documentação livre de processos e oficinas.",
                        "description": (
                            "Equipe piloto responsável por validar o fluxo de candidatura, "
                            "mural interno e acompanhamento das entregas do laboratório."
                        ),
                        "communication_guidelines": "Publicar atualizações semanais e manter registro técnico.",
                        "status": ProjectStatus.OPEN,
                        "vacancies": 8,
                        "starts_at": timezone.now().date(),
                        "is_public": True,
                    },
                )
                ProjectMembership.objects.get_or_create(
                    project=project,
                    user=admin_user,
                    defaults={"role_title": "Coordenação", "status": "ativo"},
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Bootstrap concluído com {len(labs)} laboratórios estruturados."
            )
        )

    def garantir_admin_plataforma(self):
        """Cria ou atualiza o administrador principal a partir das variáveis de ambiente."""

        username = os.getenv("LABMAKER_ADMIN_USERNAME", "admin")
        email = os.getenv("LABMAKER_ADMIN_EMAIL", "admin@labmaker.local")
        password = os.getenv("LABMAKER_ADMIN_PASSWORD", "admin123!")
        user = User.objects.filter(username=username).first()

        if not user and password:
            user = User.objects.create_superuser(
                username=username,
                email=email,
                password=password,
                full_name="Administrador da Plataforma",
                approval_status=ApprovalStatus.APPROVED,
            )
        elif user and password:
            user.email = email
            user.approval_status = ApprovalStatus.APPROVED
            user.is_staff = True
            user.is_superuser = True
            user.set_password(password)
            user.save()

        if user:
            RoleAssignment.objects.get_or_create(
                user=user,
                role=PlatformRole.ADMIN,
                lab=None,
            )
        return user
