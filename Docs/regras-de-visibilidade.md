# Regras de Visibilidade

## Camada publica

A camada publica existe para divulgacao, descoberta e orientacao de entrada.

- `Inicio`
- `Espaco Aberto`
- `Laboratorios`
- `Conteudos publicos`
- `Sobre`
- `Contato`
- `Entrar`
- `Solicitar acesso`

## Camada autenticada

A area logada existe para operacao, formacao e controle interno.

- `Painel`
- `Academico`
- `Projetos`
- `Perfil`
- `Aprovacoes`
- `Documentacao`

## Gestao condicionada por perfil

- `admin`: acesso global ao sistema e CRUD completo de laboratorios e conteudos publicos.
- `professor`: acesso de gestao dentro do escopo do laboratorio, incluindo conteudos publicos e edicao do proprio laboratorio.
- `aluno`: acesso a consumo e uso da area interna, sem permissao de gestao.

## Regras do Espaco Aberto

- Laboratorios e conteudos produzidos ficam sempre em camada publica.
- Formacoes, turmas, presenca, mural interno e operacao academica continuam logados.
- A home pode resumir a camada publica, mas nao deve virar painel administrativo.
- CRUDs do Espaco Aberto existem apenas na area autenticada e por permissao.

## Regra de manutencao

Antes de adicionar qualquer novo modulo, responder:

1. Ele pertence ao `Espaco Aberto` ou a `area autenticada`?
2. Ele e somente leitura publica ou precisa de CRUD autenticado?
3. O acesso e de `admin`, `professor` ou `aluno`?
