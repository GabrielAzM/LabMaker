# Generated manually to migrate legacy roles to admin/professor/aluno.

from django.db import migrations, models


ROLE_MAPPING = {
    "participante": "aluno",
    "instrutor": "professor",
    "coordenador_lab": "professor",
    "admin_plataforma": "admin",
}


def migrate_platform_roles(apps, schema_editor):
    """Converte valores antigos e elimina duplicidades apos o merge dos papeis."""

    ApprovalRequest = apps.get_model("accounts", "ApprovalRequest")
    RoleAssignment = apps.get_model("accounts", "RoleAssignment")

    for approval in ApprovalRequest.objects.all():
        new_role = ROLE_MAPPING.get(approval.requested_role, approval.requested_role)
        if approval.requested_role != new_role:
            approval.requested_role = new_role
            approval.save(update_fields=["requested_role"])

    seen = set()
    for assignment in RoleAssignment.objects.order_by("id"):
        new_role = ROLE_MAPPING.get(assignment.role, assignment.role)
        key = (assignment.user_id, assignment.lab_id, new_role)
        if key in seen:
            assignment.delete()
            continue

        seen.add(key)
        if assignment.role != new_role:
            assignment.role = new_role
            assignment.save(update_fields=["role"])


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(migrate_platform_roles, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="approvalrequest",
            name="requested_role",
            field=models.CharField(
                choices=[
                    ("admin", "Administrador"),
                    ("professor", "Professor"),
                    ("aluno", "Aluno"),
                ],
                default="aluno",
                max_length=30,
                verbose_name="papel solicitado",
            ),
        ),
        migrations.AlterField(
            model_name="roleassignment",
            name="role",
            field=models.CharField(
                choices=[
                    ("admin", "Administrador"),
                    ("professor", "Professor"),
                    ("aluno", "Aluno"),
                ],
                max_length=30,
                verbose_name="papel",
            ),
        ),
    ]
