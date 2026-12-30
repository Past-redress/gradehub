# GradeHub 前端镜像：Vue 3 构建 + Nginx 运行
# 构建上下文为 frontend 目录
FROM node:24-alpine AS build
WORKDIR /app

RUN npm install -g pnpm@11.28.5
COPY package.json pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile

COPY . .
RUN pnpm build

FROM nginx:1.27-alpine
RUN rm -rf /usr/share/nginx/html/*
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80
