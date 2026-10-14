# Web app image. Build from the repository root: docker build -f web/Dockerfile -t callqa-web .
# The root package.json is copied too, because the build reads the product version from it.
FROM node:24-slim AS build
WORKDIR /repo
COPY package.json ./
COPY web/package.json web/package-lock.json web/
RUN npm --prefix web ci --no-audit --no-fund
COPY web web
RUN npm --prefix web run build

FROM nginx:1.27-alpine
COPY web/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /repo/web/dist /usr/share/nginx/html
EXPOSE 80
