package app

import (
	"database/sql"
	"errors"
	"regexp"
	"strconv"
	"strings"
	"time"

	"github.com/gofiber/fiber/v2"
	"github.com/golang-jwt/jwt/v5"
	"golang.org/x/crypto/bcrypt"
)

const (
	namaCookie = "sesi"
	umurSesi   = 7 * 24 * time.Hour
)

type User struct {
	ID       int64  `json:"id"`
	Username string `json:"username"`
	Nama     string `json:"nama"`
	Role     string `json:"role"`
	Aktif    bool   `json:"aktif"`
}

var polaUsername = regexp.MustCompile(`^[a-z0-9._]{3,50}$`)

func (s *server) buatToken(uid int64) (string, error) {
	return jwt.NewWithClaims(jwt.SigningMethodHS256, jwt.RegisteredClaims{
		Subject:   strconv.FormatInt(uid, 10),
		IssuedAt:  jwt.NewNumericDate(time.Now()),
		ExpiresAt: jwt.NewNumericDate(time.Now().Add(umurSesi)),
	}).SignedString(s.cfg.JWTSecret)
}

func (s *server) setCookie(c *fiber.Ctx, token string, umur time.Duration) {
	c.Cookie(&fiber.Cookie{
		Name:     namaCookie,
		Value:    token,
		Path:     "/",
		Expires:  time.Now().Add(umur),
		HTTPOnly: true,
		Secure:   s.cfg.Produksi,
		SameSite: fiber.CookieSameSiteLaxMode,
	})
}

func (s *server) userByID(id int64) (User, error) {
	var u User
	err := s.db.QueryRow(`SELECT id, username, nama, role, aktif FROM users WHERE id = ?`, id).Scan(&u.ID, &u.Username, &u.Nama, &u.Role, &u.Aktif)
	return u, err
}

// wajibLogin: token dari cookie; status akun dibaca ulang dari DB tiap permintaan supaya
// akun yang dinonaktifkan/dihapus admin langsung tidak bisa masuk.
func (s *server) wajibLogin(c *fiber.Ctx) error {
	tok, err := jwt.ParseWithClaims(c.Cookies(namaCookie), &jwt.RegisteredClaims{}, func(t *jwt.Token) (any, error) {
		return s.cfg.JWTSecret, nil
	}, jwt.WithValidMethods([]string{"HS256"}))
	if err != nil {
		return gagal(c, 401, "Silakan login dulu")
	}
	sub, _ := tok.Claims.GetSubject()
	id, _ := strconv.ParseInt(sub, 10, 64)
	u, err := s.userByID(id)
	if err != nil || !u.Aktif {
		s.setCookie(c, "", -time.Hour)
		return gagal(c, 401, "Akun tidak aktif, hubungi admin")
	}
	c.Locals("user", u)
	return c.Next()
}

func wajibAdmin(c *fiber.Ctx) error {
	if saya(c).Role != "admin" {
		return gagal(c, 403, "Khusus admin")
	}
	return c.Next()
}

func saya(c *fiber.Ctx) User { return c.Locals("user").(User) }

func (s *server) login(c *fiber.Ctx) error {
	var req struct{ Username, Password string }
	if err := c.BodyParser(&req); err != nil {
		return gagal(c, 400, "Data tidak valid")
	}
	var u User
	var hash string
	err := s.db.QueryRow(`SELECT id, username, nama, role, aktif, password_hash FROM users WHERE username = ?`,
		strings.ToLower(strings.TrimSpace(req.Username))).Scan(&u.ID, &u.Username, &u.Nama, &u.Role, &u.Aktif, &hash)
	if errors.Is(err, sql.ErrNoRows) || (err == nil && bcrypt.CompareHashAndPassword([]byte(hash), []byte(req.Password)) != nil) {
		return gagal(c, 401, "Username atau password salah")
	}
	if err != nil {
		return err
	}
	if !u.Aktif {
		return gagal(c, 403, "Akun dinonaktifkan, hubungi admin")
	}
	token, err := s.buatToken(u.ID)
	if err != nil {
		return err
	}
	s.setCookie(c, token, umurSesi)
	return ok(c, u)
}

func (s *server) logout(c *fiber.Ctx) error {
	s.setCookie(c, "", -time.Hour)
	return ok(c, nil)
}

func (s *server) gantiPassword(c *fiber.Ctx) error {
	var req struct{ Lama, Baru string }
	if err := c.BodyParser(&req); err != nil || len(req.Baru) < 8 {
		return gagal(c, 400, "Password baru minimal 8 karakter")
	}
	var hash string
	if err := s.db.QueryRow(`SELECT password_hash FROM users WHERE id = ?`, saya(c).ID).Scan(&hash); err != nil {
		return err
	}
	if bcrypt.CompareHashAndPassword([]byte(hash), []byte(req.Lama)) != nil {
		return gagal(c, 400, "Password lama salah")
	}
	baru, err := bcrypt.GenerateFromPassword([]byte(req.Baru), bcrypt.DefaultCost)
	if err != nil {
		return err
	}
	if _, err := s.db.Exec(`UPDATE users SET password_hash = ? WHERE id = ?`, baru, saya(c).ID); err != nil {
		return err
	}
	return ok(c, nil)
}
