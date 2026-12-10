// Painel: confirmacoes, mascaras, busca de CEP, imagens e pre-visualizacao ao vivo.
(() => {
  const TAMANHO_MAXIMO = 10 * 1024 * 1024;

  // Confirmacao antes de excluir.
  document.querySelectorAll("form[data-confirmar]").forEach((form) => {
    form.addEventListener("submit", (evento) => {
      if (!window.confirm(form.dataset.confirmar)) evento.preventDefault();
    });
  });

  // Evita envio duplicado.
  document.querySelectorAll("form[data-enviando]").forEach((form) => {
    const botao = form.querySelector('button[type="submit"]');
    if (!botao) return;
    const original = botao.textContent;
    form.addEventListener("submit", () => {
      setTimeout(() => {
        botao.disabled = true;
        botao.textContent = form.dataset.enviando;
      });
    });
    window.addEventListener("pageshow", () => {
      botao.disabled = false;
      botao.textContent = original;
    });
  });

  // Mostrar/ocultar senha.
  document.querySelectorAll("[data-mostrar-senha]").forEach((botao) => {
    botao.addEventListener("click", () => {
      const campo = document.getElementById(botao.dataset.mostrarSenha);
      const mostrar = campo.type === "password";
      campo.type = mostrar ? "text" : "password";
      botao.setAttribute("aria-pressed", String(mostrar));
      botao.setAttribute("aria-label", mostrar ? "Ocultar senha" : "Mostrar senha");
      botao.querySelector("[data-olho]").hidden = mostrar;
      botao.querySelector("[data-olho-fechado]").hidden = !mostrar;
    });
  });

  // Mascaras de CEP e de valor em reais.
  const moeda = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
  const mascaras = {
    cep(valor) {
      const d = valor.replace(/\D/g, "").slice(0, 8);
      return d.length <= 5 ? d : `${d.slice(0, 5)}-${d.slice(5)}`;
    },
    moeda(valor) {
      const d = valor.replace(/\D/g, "");
      return d ? moeda.format(Number(d) / 100) : "";
    },
  };
  document.querySelectorAll("[data-mascara]").forEach((campo) => {
    campo.addEventListener("input", () => {
      campo.value = mascaras[campo.dataset.mascara](campo.value);
    });
  });

  // Endereco a partir do CEP (ViaCEP).
  document.querySelectorAll("[data-buscar-cep]").forEach((botao) => {
    const form = botao.closest("form");
    const aviso = form.querySelector("[data-erro-cep]");
    const falhar = (texto) => {
      aviso.textContent = texto;
      aviso.hidden = false;
    };
    botao.addEventListener("click", async () => {
      const cep = form.elements.cep.value.replace(/\D/g, "");
      if (cep.length !== 8) return falhar("Digite um CEP com 8 números.");
      aviso.hidden = true;
      botao.disabled = true;
      botao.textContent = "Buscando...";
      let dados = null;
      try {
        const resposta = await fetch(`https://viacep.com.br/ws/${cep}/json/`);
        if (resposta.ok) dados = await resposta.json();
      } catch {
        dados = null;
      }
      botao.disabled = false;
      botao.textContent = "Buscar endereço";
      if (!dados || dados.erro) {
        return falhar("CEP não encontrado. Verifique o número ou preencha o local manualmente.");
      }
      const numero = form.elements.numero.value;
      form.elements.local.value = [
        [dados.logradouro, numero ? `nº ${numero}` : ""].filter(Boolean).join(", "),
        dados.bairro,
        [dados.localidade, dados.uf].filter(Boolean).join(" - "),
        `CEP ${mascaras.cep(cep)}`,
      ].filter(Boolean).join(", ");
      form.elements.local.dispatchEvent(new Event("input", { bubbles: true }));
    });
  });

  // Campo de imagem: miniatura, trocar e remover.
  document.querySelectorAll("[data-campo-imagem]").forEach((bloco) => {
    const arquivo = bloco.querySelector('input[type="file"]');
    const remover = bloco.querySelector("[data-remover-valor]");
    const atual = bloco.querySelector("[data-atual]");
    const miniatura = bloco.querySelector("[data-miniatura]");
    const aviso = bloco.querySelector("[data-erro-imagem]");
    const original = miniatura.getAttribute("src") || "";
    const avisar = () => bloco.closest("form").dispatchEvent(new Event("input", { bubbles: true }));
    const mostrar = (url) => {
      bloco.dataset.url = url;
      atual.hidden = !url;
      if (url) miniatura.src = url;
      arquivo.classList.toggle("sr-only", Boolean(url));
    };
    bloco.dataset.url = original;

    arquivo.addEventListener("change", () => {
      const escolhido = arquivo.files[0];
      aviso.hidden = true;
      if (!escolhido) return;
      if (escolhido.size > TAMANHO_MAXIMO) {
        aviso.textContent = "A imagem precisa ter no máximo 10 MB.";
        aviso.hidden = false;
        arquivo.value = "";
        return;
      }
      remover.value = "0";
      mostrar(URL.createObjectURL(escolhido));
      avisar();
    });
    bloco.querySelector("[data-remover]").addEventListener("click", () => {
      arquivo.value = "";
      remover.value = "1";
      mostrar("");
      avisar();
    });
  });

  // Pre-visualizacao ao vivo: o servidor desenha, com os mesmos templates do site,
  // os dados ainda nao salvos, dentro de um iframe de verdade (responsivo).
  document.querySelectorAll("[data-previa]").forEach((previa) => {
    const quadro = previa.querySelector("iframe");
    const form = document.getElementById(previa.dataset.formulario);
    const token = form.querySelector('[name="csrfmiddlewaretoken"]').value;
    let espera;
    let pedido = 0;

    const ajustarAltura = () => {
      const raiz = quadro.contentDocument?.getElementById("previa-raiz");
      if (!raiz) return;
      quadro.style.height = `${Math.max(300, Math.ceil(raiz.getBoundingClientRect().height))}px`;
    };
    const observador = new ResizeObserver(ajustarAltura);

    const atualizar = async () => {
      const numero = ++pedido;
      const dados = new FormData();
      new FormData(form).forEach((valor, chave) => {
        if (typeof valor === "string") dados.append(chave, valor);
      });
      dados.set("imagem_url", form.querySelector("[data-campo-imagem]")?.dataset.url || "");
      let resposta;
      try {
        resposta = await fetch(previa.dataset.previa, {
          method: "POST",
          body: dados,
          headers: { "X-CSRFToken": token },
        });
      } catch {
        return;
      }
      if (!resposta.ok || resposta.redirected || numero !== pedido) return;
      const html = await resposta.text();
      const documento = quadro.contentDocument;
      const novo = new DOMParser().parseFromString(html, "text/html").getElementById("previa-raiz");
      const antigo = documento?.getElementById("previa-raiz");
      if (!novo || !antigo) return;
      const raiz = documento.importNode(novo, true);
      antigo.replaceWith(raiz);
      observador.disconnect();
      observador.observe(raiz);
      ajustarAltura();
    };

    const preparar = () => {
      // Links dentro da previa nao navegam.
      quadro.contentDocument?.addEventListener("click", (evento) => {
        if (evento.target.closest("a")) evento.preventDefault();
      });
      atualizar();
    };
    quadro.addEventListener("load", preparar);
    if (quadro.contentDocument?.readyState === "complete" && quadro.contentDocument.getElementById("previa-raiz")) {
      preparar();
    }

    form.addEventListener("input", () => {
      clearTimeout(espera);
      espera = setTimeout(atualizar, 250);
    });

    previa.querySelectorAll("[data-modo]").forEach((botao) => {
      botao.addEventListener("click", () => {
        quadro.style.width = botao.dataset.modo === "mobile" ? "375px" : "100%";
        previa.querySelectorAll("[data-modo]").forEach((outro) => {
          outro.setAttribute("aria-pressed", String(outro === botao));
        });
      });
    });
  });

  // Ao editar um registro, leva o foco para o formulario.
  if (new URLSearchParams(location.search).has("editar")) {
    document.querySelector('#formulario-admin input:not([type="hidden"])')?.focus({ preventScroll: true });
    document.getElementById("formulario-admin")?.scrollIntoView();
  }
})();
