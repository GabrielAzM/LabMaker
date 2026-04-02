# Responsividade

## Princípios

O front foi pensado para funcionar bem de celular pequeno a desktop largo sem depender de adaptações improvisadas por página. A prioridade é manter leitura, alinhamento e navegação estáveis.

## Estratégias usadas

- `container-shell` controla largura máxima e respiro lateral.
- Grids principais colapsam para uma coluna em telas menores.
- Navegação pública vira menu colapsável.
- Navegação privada usa sidebar fixa em desktop e drawer em mobile.
- Blocos densos foram transformados em listas e cards empilháveis sempre que isso melhora o uso em telas pequenas.

## Garantias adotadas

- `main` usa `overflow-x-clip` para evitar vazamento visual.
- Não há tabelas largas na navegação principal do sistema.
- Formulários usam largura total e espaçamento constante.
- Botões mantêm empilhamento vertical quando o espaço horizontal diminui.
- Breadcrumbs aceitam quebra natural por linha.

## Checklist para futuras mudanças

- Verificar a tela em largura pequena antes de consolidar o layout.
- Testar header e sidebar em transição mobile/desktop.
- Evitar inserir conteúdo em linha única quando houver chance de textos longos.
- Preferir listas empilhadas a grades rígidas em dados operacionais.
- Revisar overflow horizontal depois de qualquer componente novo.
