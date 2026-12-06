FROM node:22-alpine AS web
WORKDIR /src
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM golang:1.26-alpine AS api
WORKDIR /src
COPY backend/go.mod backend/go.sum ./
RUN go mod download
COPY backend/ ./
# data/ (bank.json + gambar soal) ikut dari repo; dibuat kosong bila tidak ada supaya build tetap jalan
RUN mkdir -p data && CGO_ENABLED=0 go build -o /tryout ./cmd/server

FROM alpine:3.20
RUN apk add --no-cache ca-certificates
WORKDIR /app
COPY --from=api /tryout ./
COPY --from=api /src/data ./data
COPY --from=web /src/dist ./dist
ENV APP_ENV=production PORT=8080 DATA_DIR=/app/data STATIC_DIR=/app/dist TZ_NAME=Asia/Jakarta
EXPOSE 8080
CMD ["./tryout"]
