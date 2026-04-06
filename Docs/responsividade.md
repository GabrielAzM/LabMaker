# Responsividade

## Principios

O sistema continua responsivo por padrao, agora com mais peso visual na home e no Espaco Aberto sem perder leitura em telas pequenas.

## Estrategias usadas

- `open-stat-grid` distribui metricas em uma, duas ou quatro colunas conforme largura.
- Cards de laboratorio e conteudo continuam empilhando verticalmente em mobile.
- Navbar publica segue colapsavel.
- Sidebar privada continua drawer em mobile e fixa em desktop.
- CRUDs internos usam formularios em coluna unica e acoes empilhadas quando necessario.

## Garantias adotadas

- A home evita tabelas largas.
- As listagens de laboratorios e conteudos usam cards em vez de grades rigidas.
- Confirmacoes de exclusao e formularios mantem largura segura em celular.
- O Espaco Aberto nao depende de hover para leitura principal.

## Checklist para futuras mudancas

- Testar home, Espaco Aberto e CRUDs em largura pequena antes de fechar a entrega.
- Revisar se novos cards mantem hierarquia de texto em uma coluna.
- Garantir que CTA principal continue visivel na primeira dobra mobile.
