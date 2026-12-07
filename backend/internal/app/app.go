package app

import (
	"database/sql"
	"encoding/json"
	"errors"
	"os"
	"path"
	"path/filepath"
	"strconv"
	"strings"
	"time"

	"cpns/internal/bank"

	"github.com/gofiber/fiber/v2"
	"github.com/gofiber/fiber/v2/middleware/helmet"
	"github.com/gofiber/fiber/v2/middleware/limiter"
	"github.com/gofiber/fiber/v2/middleware/recover"
)

type Config struct {
	DataDir   string
	StaticDir string
	JWTSecret []byte
	Produksi  bool // di belakang proxy Dokploy (HTTPS): cookie Secure + IP dari X-Forwarded-For
}

type server struct {
	db   *sql.DB
	bank *bank.Bank
	cfg  Config
}

type respon struct {
	Success bool   `json:"success"`
	Status  int    `json:"status"`
	Message string `json:"message"`
	Data    any    `json:"data,omitempty"`
}

func ok(c *fiber.Ctx, data any) error {
	return c.JSON(respon{true, 200, "OK", data})
}

func gagal(c *fiber.Ctx, status int, msg string) error {
	return c.Status(status).JSON(respon{false, status, msg, nil})
}

type materiRingkas struct {
	ID     string `json:"id"`
	Judul  string `json:"judul"`
	Jumlah int    `json:"jumlah"`
}

func New(db *sql.DB, b *bank.Bank, cfg Config) *fiber.App {
	s := &server{db, b, cfg}
	fcfg := fiber.Config{BodyLimit: 1 << 20, ErrorHandler: errorHandler}
	if cfg.Produksi {
		fcfg.ProxyHeader = fiber.HeaderXForwardedFor
	}
	f := fiber.New(fcfg)
	f.Use(recover.New())
	f.Use(helmet.New(helmet.Config{ContentSecurityPolicy: ""})) // PrimeVue menyuntikkan style inline

	f.Get("/health", func(c *fiber.Ctx) error { return c.SendString("ok") })

	api := f.Group("/api")
	api.Post("/auth/login", limiter.New(limiter.Config{
		Max:        10,
		Expiration: 5 * time.Minute,
		LimitReached: func(c *fiber.Ctx) error {
			return gagal(c, 429, "Terlalu banyak percobaan login. Coba lagi 5 menit lagi.")
		},
	}), s.login)
	api.Post("/auth/logout", s.logout)

	authed := api.Group("", s.wajibLogin)
	authed.Get("/auth/me", func(c *fiber.Ctx) error { return ok(c, saya(c)) })
	authed.Put("/auth/password", s.gantiPassword)
	authed.Get("/materi", s.daftarMateri)
	authed.Get("/materi/:id", s.detailMateri)
	authed.Get("/tryout/paket", func(c *fiber.Ctx) error { return ok(c, fiber.Map{"jumlah": b.JumlahPaket()}) })
	authed.Post("/tryout", func(c *fiber.Ctx) error {
		var req struct {
			Paket int `json:"paket"`
		}
		if err := c.BodyParser(&req); err != nil || req.Paket < 0 || req.Paket > b.JumlahPaket() {
			return gagal(c, 400, "Paket try out tidak ditemukan")
		}
		return ok(c, fiber.Map{"soal": b.SusunTryout(req.Paket), "paket": req.Paket, "durasiMenit": bank.DurasiMenit, "passingGrade": bank.PassingGrade})
	})
	authed.Post("/tryout/nilai", s.nilaiTryout)
	authed.Get("/hasil", s.daftarHasil)
	authed.Get("/hasil/:id", s.detailHasil)
	authed.Delete("/hasil", s.resetPaket)
	authed.Get("/progres", s.semuaProgres)
	authed.Get("/progres/:materi", s.ambilProgres)
	authed.Put("/progres/:materi", s.simpanProgres)

	admin := authed.Group("/admin", wajibAdmin)
	admin.Get("/users", s.daftarUser)
	admin.Post("/users", s.tambahUser)
	admin.Put("/users/:id", s.ubahUser)
	admin.Delete("/users/:id", s.hapusUser)

	api.Use(func(c *fiber.Ctx) error { return gagal(c, 404, "Endpoint tidak ditemukan") })

	// gambar soal & pembahasan hanya untuk pengguna yang login
	f.Use("/img", s.wajibLogin)
	f.Static("/img", filepath.Join(cfg.DataDir, "img"), fiber.Static{MaxAge: 86400 * 7})

	// rute Vue (/belajar/tiu01) dijawab index.html; alamat berekstensi tetap ke Static
	f.Use(func(c *fiber.Ctx) error {
		p := c.Path()
		if strings.HasPrefix(p, "/api") || strings.HasPrefix(p, "/img") || path.Ext(p) != "" {
			return c.Next()
		}
		html, err := os.ReadFile(filepath.Join(cfg.StaticDir, "index.html"))
		if err != nil {
			return gagal(c, 404, "Frontend belum di-build (cd frontend && npm run build)")
		}
		c.Set("Cache-Control", "no-cache")
		c.Type("html")
		return c.Send(html)
	})
	f.Static("/", cfg.StaticDir, fiber.Static{MaxAge: 86400 * 30})
	return f
}

func errorHandler(c *fiber.Ctx, err error) error {
	var fe *fiber.Error
	if errors.As(err, &fe) {
		return gagal(c, fe.Code, fe.Message)
	}
	return gagal(c, 500, "Terjadi kesalahan di server")
}

func (s *server) daftarMateri(c *fiber.Ctx) error {
	out := map[string][]materiRingkas{}
	for _, k := range bank.Kategori {
		for _, m := range s.bank.Materi[k] {
			out[k] = append(out[k], materiRingkas{m.ID, m.Judul, len(m.Soal)})
		}
	}
	return ok(c, out)
}

func (s *server) detailMateri(c *fiber.Ctx) error {
	m, k, found := s.bank.CariMateri(c.Params("id"))
	if !found {
		return gagal(c, 404, "Materi tidak ditemukan")
	}
	// rangkuman di data/rangkuman/<id>.txt; materi "(Part 2)" memakai rangkuman materi utamanya
	id := m.ID
	if dasar, part2 := strings.CutSuffix(m.Judul, " (Part 2)"); part2 {
		for _, x := range s.bank.Materi[k] {
			if x.Judul == dasar {
				id = x.ID
			}
		}
	}
	rangkuman, _ := os.ReadFile(filepath.Join(s.cfg.DataDir, "rangkuman", id+".txt")) // belum ada = kosong
	// checkout git di Windows bisa mengubah akhir baris jadi CRLF; frontend memecah paragraf per "\n\n"
	teks := strings.ReplaceAll(string(rangkuman), "\r\n", "\n")
	return ok(c, fiber.Map{"id": m.ID, "judul": m.Judul, "kategori": k, "soal": m.Soal, "rangkuman": teks})
}

func (s *server) nilaiTryout(c *fiber.Ctx) error {
	var req struct {
		Soal  []string          `json:"soal"`
		Jawab map[string]string `json:"jawab"`
		Paket int               `json:"paket"` // hanya label riwayat; 0 = acak
	}
	if err := c.BodyParser(&req); err != nil || len(req.Soal) == 0 || len(req.Soal) > 200 || req.Paket < 0 || req.Paket > s.bank.JumlahPaket() {
		return gagal(c, 400, "Data jawaban tidak valid")
	}
	for _, j := range req.Jawab {
		if len(j) > 1 || (j != "" && !strings.Contains("ABCDE", j)) {
			return gagal(c, 400, "Jawaban harus A-E")
		}
	}
	h, err := s.bank.Nilai(req.Soal, req.Jawab)
	if err != nil {
		return gagal(c, 400, err.Error())
	}
	isi, _ := json.Marshal(fiber.Map{"hasil": h, "paket": req.Paket, "passingGrade": bank.PassingGrade})
	lulus := h.Lulus["TWK"] && h.Lulus["TIU"] && h.Lulus["TKP"]
	res, err := s.db.Exec(`INSERT INTO tryout_hasil (user_id, total, lulus, hasil) VALUES (?, ?, ?, ?)`, saya(c).ID, h.Total, lulus, isi)
	if err != nil {
		return err
	}
	id, _ := res.LastInsertId()
	return ok(c, fiber.Map{"id": id})
}

func (s *server) daftarHasil(c *fiber.Ctx) error {
	// ringkasan saja (tanpa detail 110 soal) untuk riwayat di beranda
	rows, err := s.db.Query(`
		SELECT id, dibuat, JSON_EXTRACT(hasil, '$.hasil.nilai'), JSON_EXTRACT(hasil, '$.hasil.lulus'), JSON_EXTRACT(hasil, '$.paket'), total
		FROM tryout_hasil WHERE user_id = ? ORDER BY id DESC LIMIT 100`, saya(c).ID)
	if err != nil {
		return err
	}
	defer rows.Close()
	type ringkas struct {
		ID      int64           `json:"id"`
		Tanggal time.Time       `json:"tanggal"`
		Nilai   json.RawMessage `json:"nilai"`
		Lulus   json.RawMessage `json:"lulus"`
		Paket   json.RawMessage `json:"paket"` // null untuk hasil lama sebelum ada paket
		Total   int             `json:"total"`
	}
	out := []ringkas{}
	for rows.Next() {
		var r ringkas
		var nilai, lulus, paket []byte
		if err := rows.Scan(&r.ID, &r.Tanggal, &nilai, &lulus, &paket, &r.Total); err != nil {
			return err
		}
		r.Nilai, r.Lulus, r.Paket = nilai, lulus, paket
		out = append(out, r)
	}
	return ok(c, out)
}

// resetPaket menghapus riwayat try out milik sendiri untuk satu paket (?paket=N, 0 = acak)
func (s *server) resetPaket(c *fiber.Ctx) error {
	p := c.QueryInt("paket", -1)
	if p < 0 || p > s.bank.JumlahPaket() {
		return gagal(c, 400, "Paket try out tidak ditemukan")
	}
	// hasil lama tanpa field paket dihitung sebagai acak, sama seperti di frontend
	_, err := s.db.Exec(`DELETE FROM tryout_hasil WHERE user_id = ? AND IFNULL(JSON_UNQUOTE(JSON_EXTRACT(hasil, '$.paket')), '0') = ?`,
		saya(c).ID, strconv.Itoa(p))
	if err != nil {
		return err
	}
	return ok(c, nil)
}

func (s *server) detailHasil(c *fiber.Ctx) error {
	var isi []byte
	var tanggal time.Time
	var pemilik int64
	err := s.db.QueryRow(`SELECT user_id, dibuat, hasil FROM tryout_hasil WHERE id = ?`, c.Params("id")).Scan(&pemilik, &tanggal, &isi)
	if errors.Is(err, sql.ErrNoRows) || (err == nil && pemilik != saya(c).ID && saya(c).Role != "admin") {
		return gagal(c, 404, "Hasil tidak ditemukan")
	}
	if err != nil {
		return err
	}
	var out map[string]any
	if err := json.Unmarshal(isi, &out); err != nil {
		return err
	}
	out["tanggal"] = tanggal
	return ok(c, out)
}

func (s *server) semuaProgres(c *fiber.Ctx) error {
	rows, err := s.db.Query(`SELECT materi_id, data FROM progres_belajar WHERE user_id = ?`, saya(c).ID)
	if err != nil {
		return err
	}
	defer rows.Close()
	out := map[string]json.RawMessage{}
	for rows.Next() {
		var id string
		var data []byte
		if err := rows.Scan(&id, &data); err != nil {
			return err
		}
		out[id] = data
	}
	return ok(c, out)
}

func (s *server) ambilProgres(c *fiber.Ctx) error {
	var data []byte
	err := s.db.QueryRow(`SELECT data FROM progres_belajar WHERE user_id = ? AND materi_id = ?`, saya(c).ID, c.Params("materi")).Scan(&data)
	if errors.Is(err, sql.ErrNoRows) {
		return ok(c, nil)
	}
	if err != nil {
		return err
	}
	return ok(c, json.RawMessage(data))
}

func (s *server) simpanProgres(c *fiber.Ctx) error {
	id := c.Params("materi")
	if _, _, found := s.bank.CariMateri(id); !found {
		return gagal(c, 404, "Materi tidak ditemukan")
	}
	body := c.Body()
	if !json.Valid(body) || len(body) > 60000 {
		return gagal(c, 400, "Data progres tidak valid")
	}
	_, err := s.db.Exec(`INSERT INTO progres_belajar (user_id, materi_id, data) VALUES (?, ?, ?)
		ON DUPLICATE KEY UPDATE data = VALUES(data)`, saya(c).ID, id, body)
	if err != nil {
		return err
	}
	return ok(c, nil)
}
