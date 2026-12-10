// Gera static/css/morada.css a partir de estilos/morada.css.
// Uso: node estilos/compilar.js  (precisa de: npm install postcss @tailwindcss/postcss tailwindcss)
// MORADA_NODE_DIR aponta para outra pasta que ja tenha esses pacotes instalados.
const fs = require("fs");
const path = require("path");
const { createRequire } = require("module");

const raiz = path.resolve(__dirname, "..");
const base = process.env.MORADA_NODE_DIR || raiz;
const exigir = createRequire(path.join(base, "package.json"));
const postcss = exigir("postcss");
const tailwind = exigir("@tailwindcss/postcss");

const entrada = path.join(__dirname, "morada.css");
const saida = path.join(raiz, "static", "css", "morada.css");

postcss([tailwind({ base: __dirname, optimize: { minify: true } })])
  .process(fs.readFileSync(entrada, "utf8"), { from: entrada, to: saida })
  .then((resultado) => {
    fs.mkdirSync(path.dirname(saida), { recursive: true });
    fs.writeFileSync(saida, resultado.css);
    console.log(`CSS gerado: ${resultado.css.length} caracteres`);
  })
  .catch((erro) => {
    // Com o pacote instalado fora deste projeto, o "tailwindcss" precisa ser resolvido por NODE_PATH.
    console.error(erro.message);
    process.exit(1);
  });
