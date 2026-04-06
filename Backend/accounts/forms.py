"""Formulários do módulo de contas com rótulos e notas em português."""

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from labs.models import Lab

from .models import ApprovalRequest, PlatformRole, User


class FormularioCadastro(UserCreationForm):
    """Coleta os dados mínimos para criar uma conta pendente de aprovação."""

    full_name = forms.CharField(label="Nome completo", max_length=150)
    email = forms.EmailField(label="E-mail")
    requested_role = forms.ChoiceField(
        label="Perfil solicitado",
        choices=[
            (PlatformRole.STUDENT, PlatformRole.STUDENT.label),
            (PlatformRole.TEACHER, PlatformRole.TEACHER.label),
        ],
        initial=PlatformRole.STUDENT,
        help_text="Perfis de administrador são criados internamente.",
    )
    requested_lab = forms.ModelChoiceField(
        label="Laboratório de interesse",
        queryset=Lab.objects.filter(is_active=True),
        required=False,
        empty_label="Selecione um laboratório",
        help_text="Esse vínculo ajuda a encaminhar a solicitação para a coordenação correta.",
    )
    motivation = forms.CharField(
        label="Como você pretende participar?",
        widget=forms.Textarea(attrs={"rows": 4}),
        help_text="Esse texto dá contexto para quem for aprovar o cadastro.",
    )

    class Meta(UserCreationForm.Meta):
        """Mantém o cadastro alinhado ao modelo de usuário personalizado."""

        model = User
        fields = (
            "username",
            "full_name",
            "email",
            "requested_role",
            "requested_lab",
            "motivation",
            "password1",
            "password2",
        )

    def save(self, commit=True):
        """Cria o usuário e abre a solicitação de aprovação correspondente."""

        user = super().save(commit=False)
        user.full_name = self.cleaned_data["full_name"]
        user.email = self.cleaned_data["email"]
        user.primary_lab = self.cleaned_data.get("requested_lab")
        if commit:
            user.save()
            ApprovalRequest.objects.create(
                user=user,
                requested_role=self.cleaned_data["requested_role"],
                requested_lab=self.cleaned_data.get("requested_lab"),
                motivation=self.cleaned_data["motivation"],
            )
        return user


class FormularioEntrar(AuthenticationForm):
    """Personaliza os rótulos do formulário de autenticação."""

    username = forms.CharField(label="Usuário")
    password = forms.CharField(label="Senha", strip=False, widget=forms.PasswordInput)


class FormularioPerfil(forms.ModelForm):
    """Permite que a pessoa atualize os dados básicos do próprio perfil."""

    class Meta:
        """Restringe a edição aos campos que não afetam permissões do sistema."""

        model = User
        fields = ("full_name", "email", "bio", "primary_lab")
        widgets = {"bio": forms.Textarea(attrs={"rows": 4})}
