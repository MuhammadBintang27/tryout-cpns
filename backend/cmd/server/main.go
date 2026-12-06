package main

import (
	"log"
	"os"
	"path/filepath"
	"time"
	_ "time/tzdata" // image alpine/Windows tanpa data zona waktu

	"cpns/internal/app"
	"cpns/internal/bank"
	"cpns/internal/db"

	"github.com/joho/godotenv"
)

func env(k, def string) string {
	if v := os.Getenv(k); v != "" {
		return v
	}
	return def
}

func main() {
	_ = godotenv.Load() // .env lokal; di Dokploy variabel datang dari tab Environment
	if loc, err := time.LoadLocation(env("TZ_NAME", "Asia/Jakarta")); err == nil {
		time.Local = loc
	}
	secret := os.Getenv("JWT_SECRET")
	if os.Getenv("DB_DSN") == "" || len(secret) < 32 {
		log.Fatal("DB_DSN wajib diisi dan JWT_SECRET minimal 32 karakter")
	}

	dataDir := env("DATA_DIR", "data")
	b, err := bank.Load(filepath.Join(dataDir, "bank.json"))
	if err != nil {
		log.Fatalf("Gagal memuat bank soal (jalankan python tools/extract.py dulu): %v", err)
	}
	conn, err := db.Connect(os.Getenv("DB_DSN"))
	if err != nil {
		log.Fatal(err)
	}
	if dibuat, err := db.PastikanAdmin(conn, os.Getenv("ADMIN_USERNAME"), os.Getenv("ADMIN_PASSWORD")); err != nil {
		log.Fatal(err)
	} else if dibuat {
		log.Printf("Akun admin %q dibuat dari ADMIN_USERNAME", os.Getenv("ADMIN_USERNAME"))
	}

	port := env("PORT", "8090")
	f := app.New(conn, b, app.Config{
		DataDir:   dataDir,
		StaticDir: env("STATIC_DIR", "../frontend/dist"),
		JWTSecret: []byte(secret),
		Produksi:  os.Getenv("APP_ENV") == "production",
	})
	log.Printf("Try Out SKD jalan di http://localhost:%s", port)
	log.Fatal(f.Listen(":" + port))
}
