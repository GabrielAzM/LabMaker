# Arquitetura do Front-End

## Objetivo

O front foi reorganizado para separar com clareza a frente pública da área autenticada sem abandonar Django Templates como base principal. A ideia central é manter uma camada institucional enxuta para visitantes e um shell funcional para o uso diário depois do login.

## Estrutura de templates

- `Frontend/templates/layouts/base_public.html`: casca da área pública.
- `Frontend/templates/layouts/base_private.html`: casca da área autenticada.
- `Frontend/templates/partials/`: componentes reutilizáveis de navegação, alertas, hero, CTA, breadcrumbs e formulários.
- `Frontend/templates/pages/public/`: páginas abertas ao visitante.
- `Frontend/templates/pages/private/`: páginas internas por módulo.

## Separação entre público e autenticado

- A área pública trabalha com header simples, hero, seções institucionais curtas, CTA e footer.
- A área autenticada usa barra superior, navegação lateral, hierarquia de títulos e blocos preparados para crescer com os módulos.
- O shell público evita destacar links internos na navegação do visitante.
- O shell privado concentra acesso a laboratórios, acadêmico, projetos, publicações e documentação.

## Pipeline de assets

- Fonte de estilos: `Frontend/src/styles/`.
- Fonte de scripts: `Frontend/src/scripts/`.
- Build final: `Frontend/static/build/main.css` e `Frontend/static/js/app.js`.
- Bibliotecas locais sincronizadas para `Frontend/static/vendor/` por `scripts/sync_frontend_vendor.mjs`.

## Regras de manutenção

- Novas páginas públicas devem herdar `base_public.html`.
- Novas páginas internas devem herdar `base_private.html`.
- Componentes repetidos devem virar partial antes de duplicar marcação.
- Mudanças visuais globais devem passar primeiro por `tokens.css`, `base.css` e `components.css`.
- Não inserir assets remotos, CDNs ou fontes externas obrigatórias.
