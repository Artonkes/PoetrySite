FROM node:22-alpine AS build

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

# Same-domain deploy: "/" means requests go to /api and /admin on the current host.
# Override for a separate API domain, e.g. --build-arg VITE_API_URL=https://api.example.com
ARG VITE_API_URL=/
ENV VITE_API_URL=$VITE_API_URL
RUN npm run build


FROM nginx:1.27-alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80
