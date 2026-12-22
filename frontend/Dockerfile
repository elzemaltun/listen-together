# Image for the frontend, in two stages.

# Stage 1: build the React app into plain HTML/CSS/JS files (the dist/ folder)
FROM node:22-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 2: serve those files with nginx. Node is not needed anymore, so the final image is small.
FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
