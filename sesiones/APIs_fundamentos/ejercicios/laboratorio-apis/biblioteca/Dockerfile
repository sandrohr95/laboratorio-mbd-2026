# json-server: convierte un archivo JSON en una API REST, sin escribir código
FROM node:22-alpine
RUN npm install -g json-server@0.17.4
WORKDIR /datos
EXPOSE 3000
# Lee db.json al arrancar y guarda en él cada cambio que se hace por la API.
# Si cambias db.json a mano, reinicia el servicio: docker compose restart biblioteca
CMD ["json-server", "--host", "0.0.0.0", "--port", "3000", "db.json"]
