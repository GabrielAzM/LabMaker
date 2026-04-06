// Interações mínimas do layout: menu móvel e fechamento de avisos.
const botaoNavegacao = document.querySelector(".nav-toggle");
const navegacaoPrincipal = document.querySelector(".main-nav");

if (botaoNavegacao && navegacaoPrincipal) {
  botaoNavegacao.addEventListener("click", () => {
    navegacaoPrincipal.classList.toggle("is-open");
  });

  navegacaoPrincipal.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
      navegacaoPrincipal.classList.remove("is-open");
    });
  });
}

document.querySelectorAll(".flash-close").forEach((button) => {
  button.addEventListener("click", () => {
    button.closest(".flash")?.remove();
  });
});
