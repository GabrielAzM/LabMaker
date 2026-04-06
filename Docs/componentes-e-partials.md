# Componentes e Partials

## Layouts

- `layouts/base_public.html`: casca da home, do Espaco Aberto e das paginas abertas.
- `layouts/base_private.html`: casca da area interna.

## Partials principais

- `partials/navbar_public.html`: navegacao publica com link para `Espaco Aberto`.
- `partials/navbar_private.html`: barra superior da area interna com atalho para a camada aberta.
- `partials/private/sidebar.html`: navegacao lateral com separacao entre operacao interna e gestao do Espaco Aberto.
- `partials/hero.html`: hero reutilizado na home.
- `partials/cta_section.html`: CTA final das paginas publicas.
- `partials/form_fields.html`: renderizacao uniforme dos formularios Django.

## Templates compartilhados de gestao

- `pages/private/management/form.html`: formulario generico para criacao e edicao.
- `pages/private/management/confirm_delete.html`: confirmacao generica de remocao.

## Templates de CRUD ativos

- `pages/private/labs/management_list.html`: listagem interna de laboratorios.
- `pages/private/portal/management_list.html`: listagem interna de conteudos publicos.

## Templates publicos novos

- `pages/public/open_space/index.html`: hub do Espaco Aberto.
- `pages/public/open_space/lab_list.html`: catalogo publico de laboratorios.
- `pages/public/open_space/lab_detail.html`: detalhe publico de laboratorio.
- `pages/public/open_space/content_list.html`: listagem publica de conteudos.
- `pages/public/open_space/content_detail.html`: detalhe publico de conteudo.

## Regra de manutencao

- Se um CRUD novo seguir o mesmo padrao visual, reaproveitar `pages/private/management/`.
- Se um bloco visual for compartilhado entre home e Espaco Aberto, promover para partial antes de duplicar.
- Toda alteracao em partial ou layout deve ser registrada em `Docs`.
