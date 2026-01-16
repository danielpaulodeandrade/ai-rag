# Build Stage
FROM node:18-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

# Production Stage (Nginx)
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
# Configuração opcional do Nginx para lidar com React Router se necessário
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]