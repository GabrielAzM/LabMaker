# Arquitetura do Front-End

## Objetivo

O front agora separa a plataforma em duas camadas bem explicitas:

1. `Espaco Aberto`: camada publica para divulgacao de laboratorios e conteudos produzidos.
2. `Area autenticada`: camada logada para curso de formacao, projetos, aprovacoes e conteudo interno.

## Estrutura principal

- `Frontend/templates/layouts/base_public.html`: casca da home, do Espaco Aberto e das paginas institucionais.
- `Frontend/templates/layouts/base_private.html`: casca da area autenticada.
- `Frontend/templates/pages/public/home.html`: home orientada a divulgacao.
- `Frontend/templates/pages/public/open_space/`: telas publicas do Espaco Aberto.
- `Frontend/templates/pages/private/labs/management_list.html`: listagem interna de gestao de laboratorios.
- `Frontend/templates/pages/private/portal/management_list.html`: listagem interna de gestao de conteudos publicos.
- `Frontend/templates/pages/private/management/`: formularios e confirmacoes compartilhadas pelos CRUDs.

## Fluxos publicos

- `/`: home publica.
- `/espaco-aberto/`: hub de divulgacao.
- `/labs/`: catalogo publico de laboratorios.
- `/labs/<slug>/`: detalhe publico de laboratorio.
- `/espaco-aberto/conteudos/`: listagem publica de conteudos.
- `/espaco-aberto/conteudos/<slug>/`: detalhe publico de conteudo.

## Fluxos autenticados

- `/painel/`: area interna principal.
- `/academico/`: formacao, turmas, presenca e certificados.
- `/projetos/`: projetos e mural interno.
- `/contas/perfil/`: perfil pessoal.
- `/contas/aprovacoes/`: revisao de acesso.
- `/labs/gestao/`: CRUD interno de laboratorios.
- `/espaco-aberto/conteudos/gestao/`: CRUD interno de conteudos publicos.

## Navegacao

- A navbar publica agora inclui `Espaco Aberto`.
- A sidebar privada deixa de tratar laboratorios e publicacoes como modulos internos de leitura.
- A gestao do Espaco Aberto aparece na area logada somente para perfis com permissao.

## Regras de manutencao

- Qualquer nova tela publica deve escolher se pertence a `home` ou `Espaco Aberto`.
- CRUDs de divulgacao devem reutilizar os templates genericos em `pages/private/management/`.
- Mudancas de rotas publicas ou privadas precisam ser refletidas em `Docs/regras-de-visibilidade.md` e `Docs/cruds-espaco-aberto.md`.
