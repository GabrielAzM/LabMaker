# Componentes e Partials

## Layouts

- `layouts/base_public.html`: carrega assets locais, navbar pública, alertas e footer.
- `layouts/base_private.html`: organiza sidebar, topbar, alertas e miolo da área autenticada.

## Partials principais

- `partials/navbar_public.html`: navegação de visitante e retorno rápido ao painel quando a pessoa já está autenticada.
- `partials/navbar_private.html`: barra superior da área interna.
- `partials/private/sidebar.html`: navegação lateral principal dos módulos internos.
- `partials/footer.html`: rodapé institucional.
- `partials/alerts.html`: mensagens do Django com fechamento local.
- `partials/hero.html`: hero reutilizável para páginas públicas.
- `partials/cta_section.html`: bloco de chamada final para páginas públicas.
- `partials/breadcrumbs.html`: trilha de navegação interna.
- `partials/form_fields.html`: renderização consistente de formulários Django.

## Partials do painel

- `partials/private/dashboard/activities.html`: próximas atividades e vínculos pessoais.
- `partials/private/dashboard/publications.html`: resumo de publicações recentes.
- `partials/private/dashboard/coordination.html`: fila resumida de aprovações.

## Critérios para criar novos partials

- Criar partial quando a marcação aparecer em mais de uma página.
- Preferir partial quando houver lógica visual compartilhada.
- Evitar partial para trechos muito específicos de uma única tela.
- Adicionar comentário curto quando o componente tiver papel estrutural importante.
