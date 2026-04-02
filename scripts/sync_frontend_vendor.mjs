import { copyFile, mkdir } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";


const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);
const raizProjeto = resolve(__dirname, "..");

const arquivos = [
  {
    origem: resolve(raizProjeto, "node_modules/htmx.org/dist/htmx.min.js"),
    destino: resolve(raizProjeto, "Frontend/static/vendor/htmx.min.js"),
  },
  {
    origem: resolve(raizProjeto, "node_modules/alpinejs/dist/cdn.min.js"),
    destino: resolve(raizProjeto, "Frontend/static/vendor/alpine.min.js"),
  },
  {
    origem: resolve(raizProjeto, "node_modules/lucide/dist/umd/lucide.min.js"),
    destino: resolve(raizProjeto, "Frontend/static/vendor/lucide.min.js"),
  },
  {
    origem: resolve(raizProjeto, "Frontend/src/scripts/app.js"),
    destino: resolve(raizProjeto, "Frontend/static/js/app.js"),
  },
];

for (const arquivo of arquivos) {
  await mkdir(dirname(arquivo.destino), { recursive: true });
  await copyFile(arquivo.origem, arquivo.destino);
}

console.log("Assets de front sincronizados com sucesso.");
