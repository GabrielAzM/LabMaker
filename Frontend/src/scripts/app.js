document.addEventListener("alpine:init", () => {
  Alpine.data("navegacaoPublica", () => ({
    aberta: false,
    alternar() {
      this.aberta = !this.aberta;
    },
    fechar() {
      this.aberta = false;
    },
  }));

  Alpine.data("cascaPrivada", () => ({
    menuAberto: false,
    abrirMenu() {
      this.menuAberto = true;
    },
    fecharMenu() {
      this.menuAberto = false;
    },
  }));

  Alpine.data("abasPainel", (padrao = "atividades") => ({
    ativa: padrao,
    selecionar(secao) {
      this.ativa = secao;
    },
  }));
});

const renderizarIcones = () => {
  if (window.lucide) {
    window.lucide.createIcons();
  }
};

document.addEventListener("DOMContentLoaded", renderizarIcones);
document.body.addEventListener("htmx:afterSwap", renderizarIcones);
document.body.addEventListener("htmx:afterSettle", renderizarIcones);
