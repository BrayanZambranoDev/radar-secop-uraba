// Framework solo copia a dist los archivos que usan las páginas. El favicon y las imágenes
// de vista previa (og/) los nombra el encabezado HTML, así que se copian aquí después del build.
import {cpSync, copyFileSync} from "node:fs";

copyFileSync("src/favicon.svg", "dist/favicon.svg");
cpSync("src/og", "dist/og", {recursive: true});
console.log("Copiados: favicon.svg y og/");
