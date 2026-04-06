# CRUDs do Espaco Aberto

## Objetivo

Documentar os CRUDs implementados para a camada publica do projeto e as regras de permissao associadas.

## Perfis do sistema

- `admin`: gestao global.
- `professor`: gestao por laboratorio.
- `aluno`: uso interno sem CRUD de divulgacao.

## CRUD 1: Laboratorios

### Escopo funcional

- Criar laboratorio.
- Listar laboratorios do escopo.
- Editar laboratorio.
- Remover laboratorio.
- Abrir visualizacao publica do laboratorio.

### Permissoes

- `admin`: CRUD completo.
- `professor`: pode editar laboratorios do proprio escopo.
- `aluno`: sem acesso.

### Rotas

- `GET /labs/gestao/`
- `GET|POST /labs/gestao/novo/`
- `GET|POST /labs/gestao/<slug>/editar/`
- `GET|POST /labs/gestao/<slug>/remover/`

## CRUD 2: Conteudos publicos

### Escopo funcional

- Criar conteudo publico.
- Listar conteudos do escopo.
- Editar conteudo publico.
- Remover conteudo publico.
- Abrir visualizacao publica do conteudo.

### Permissoes

- `admin`: CRUD completo, inclusive conteudos globais sem laboratorio.
- `professor`: CRUD dentro do laboratorio do proprio escopo.
- `aluno`: sem acesso.

### Rotas

- `GET /espaco-aberto/conteudos/gestao/`
- `GET|POST /espaco-aberto/conteudos/novo/`
- `GET|POST /espaco-aberto/conteudos/<slug>/editar/`
- `GET|POST /espaco-aberto/conteudos/<slug>/remover/`

## Camada publica associada

- `GET /espaco-aberto/`
- `GET /labs/`
- `GET /labs/<slug>/`
- `GET /espaco-aberto/conteudos/`
- `GET /espaco-aberto/conteudos/<slug>/`

## Observacoes de implementacao

- Os formularios de CRUD reutilizam templates genericos em `pages/private/management/`.
- O modelo `Announcement` segue como base tecnica dos conteudos do Espaco Aberto.
- O modelo `Lab` continua como base tecnica dos laboratorios.
- A home publica puxa dados dessas entidades para reforcar divulgacao.

## Manutencao

- Se um novo CRUD publico surgir, registrar aqui:
  - entidade;
  - permissao por perfil;
  - rotas;
  - templates;
  - efeitos na home e no Espaco Aberto.
