# ==============================================================================
# Stage 1 : Build de l'application Angular 21
# ==============================================================================
FROM node:22-alpine AS builder

WORKDIR /app

# Copier les manifests et installer les dépendances
COPY package.json package-lock.json ./
RUN npm ci --legacy-peer-deps

# Copier le code source et compiler pour la production
COPY . .
RUN npm run build

# ==============================================================================
# Stage 2 : Serveur web léger Nginx
# ==============================================================================
FROM nginx:1.27-alpine

# Copier la configuration SPA Nginx
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copier le build Angular généré dans dist/fracture-frontend/browser
COPY --from=builder /app/dist/fracture-frontend/browser /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
