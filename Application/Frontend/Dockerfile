FROM node:26-alpine AS builder
WORKDIR /app
COPY package.json package-lock.json tsconfig.json ./
RUN npm ci
COPY src/ ./src/
RUN npx tsc

FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /app/build /usr/share/nginx/html
COPY index.html /usr/share/nginx/html/index.html
COPY css/ /usr/share/nginx/html/css/
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
