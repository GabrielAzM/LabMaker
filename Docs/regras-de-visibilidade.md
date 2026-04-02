# Regras de Visibilidade

## Área pública

As páginas públicas existem para apresentação institucional e entrada no sistema.

- `Início`
- `Sobre`
- `Contato`
- `Entrar`
- `Solicitar acesso`

Na área pública não aparecem atalhos para módulos internos, listagens operacionais ou blocos administrativos.

## Área autenticada

Depois do login, o fluxo principal passa para o shell privado.

- `Painel`
- `Laboratórios`
- `Acadêmico`
- `Projetos`
- `Publicações`
- `Perfil`
- `Documentação`

## Regras condicionais

- O link de aprovações só aparece para quem pode revisar acessos.
- A home pública não mostra módulos internos para visitantes.
- Quando uma pessoa autenticada visita a frente pública, o topo oferece retorno ao painel sem transformar a home em dashboard.
- A fila de aprovações, publicações internas completas e centro de documentação exigem autenticação.

## Regra de manutenção

Qualquer novo módulo deve responder a duas perguntas antes de entrar na navegação:

1. Ele pertence ao fluxo público ou ao privado?
2. Ele deve aparecer para todo usuário autenticado ou apenas para perfis com permissão específica?
