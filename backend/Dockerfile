# GradeHub 后端镜像：Maven 构建 + JDK 21 运行
# 构建上下文必须是仓库根目录（需要同时复制 database/ 与 backend/）
FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /workspace

COPY database ./database
COPY backend ./backend

RUN cd backend && mvn -B -q -DskipTests package

FROM eclipse-temurin:21-jre
WORKDIR /app

# 以非 root 用户运行，运行镜像内已有 nobody 用户（uid 65534）
COPY --from=build /workspace/backend/target/*.jar /app/app.jar
RUN chown -R 65534:65534 /app
USER 65534:65534

EXPOSE 8080
ENV SPRING_PROFILES_ACTIVE=mysql JAVA_OPTS="-Xms256m -Xmx512m"
ENTRYPOINT ["sh", "-c", "exec java $JAVA_OPTS -jar /app/app.jar"]
