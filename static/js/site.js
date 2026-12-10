// Interacoes do site: menu do celular, faixa de avisos e entrada ao rolar.
(() => {
  // Menu hamburguer (site e painel).
  document.querySelectorAll("[data-menu]").forEach((botao) => {
    const menu = document.getElementById(botao.dataset.menu);
    const barras = botao.querySelectorAll("[data-barra]");
    const alternar = (aberto) => {
      botao.setAttribute("aria-expanded", String(aberto));
      botao.setAttribute("aria-label", aberto ? "Fechar menu" : "Abrir menu");
      menu.inert = !aberto;
      menu.classList.toggle("grid-rows-[1fr]", aberto);
      menu.classList.toggle("grid-rows-[0fr]", !aberto);
      barras[0].classList.toggle("translate-y-[7px]", aberto);
      barras[0].classList.toggle("rotate-45", aberto);
      barras[1].classList.toggle("opacity-0", aberto);
      barras[2].classList.toggle("-translate-y-[7px]", aberto);
      barras[2].classList.toggle("-rotate-45", aberto);
    };
    botao.addEventListener("click", () => alternar(botao.getAttribute("aria-expanded") !== "true"));
    document.addEventListener("keydown", (evento) => {
      if (evento.key === "Escape" && botao.getAttribute("aria-expanded") === "true") {
        alternar(false);
        botao.focus();
      }
    });
  });

  // Pausar/retomar a faixa de avisos.
  document.querySelectorAll("[data-pausar]").forEach((botao) => {
    const faixa = document.getElementById(botao.dataset.pausar);
    botao.addEventListener("click", () => {
      const pausado = botao.getAttribute("aria-pressed") !== "true";
      botao.setAttribute("aria-pressed", String(pausado));
      botao.setAttribute("aria-label", pausado ? "Retomar faixa de avisos" : "Pausar faixa de avisos");
      faixa.dataset.pausado = String(pausado);
      botao.querySelector('[data-icone="pausa"]').hidden = pausado;
      botao.querySelector('[data-icone="tocar"]').hidden = !pausado;
    });
  });

  // Secoes que surgem quando chegam a tela. Sem JavaScript, ficam visiveis.
  const semMovimento = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!semMovimento && "IntersectionObserver" in window) {
    const observador = new IntersectionObserver(
      (entradas) => {
        entradas.forEach((entrada) => {
          if (!entrada.isIntersecting) return;
          entrada.target.classList.add("revelado");
          observador.unobserve(entrada.target);
        });
      },
      { threshold: 0.2 }
    );
    document.querySelectorAll("[data-revelar]").forEach((elemento) => {
      elemento.classList.add("revelar");
      observador.observe(elemento);
    });
  }
})();
