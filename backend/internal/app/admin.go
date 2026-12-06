package app

import (
	"database/sql"
	"errors"
	"strings"

	"github.com/go-sql-driver/mysql"
	"github.com/gofiber/fiber/v2"
	"golang.org/x/crypto/bcrypt"
)

type userAdmin struct {
	User
	Dibuat  string `json:"dibuat"`
	Tryout  int    `json:"tryout"`
	Terbaik *int   `json:"terbaik"`
}

func (s *server) daftarUser(c *fiber.Ctx) error {
	rows, err := s.db.Query(`
		SELECT u.id, u.username, u.nama, u.role, u.aktif, DATE_FORMAT(u.dibuat, '%Y-%m-%dT%H:%i:%s'),
		       COUNT(h.id), MAX(h.total)
		FROM users u LEFT JOIN tryout_hasil h ON h.user_id = u.id
		GROUP BY u.id ORDER BY u.role, u.nama`)
	if err != nil {
		return err
	}
	defer rows.Close()
	out := []userAdmin{}
	for rows.Next() {
		var u userAdmin
		var best sql.NullInt64
		if err := rows.Scan(&u.ID, &u.Username, &u.Nama, &u.Role, &u.Aktif, &u.Dibuat, &u.Tryout, &best); err != nil {
			return err
		}
		if best.Valid {
			v := int(best.Int64)
			u.Terbaik = &v
		}
		out = append(out, u)
	}
	return ok(c, out)
}

type formUser struct {
	Username string `json:"username"`
	Nama     string `json:"nama"`
	Password string `json:"password"`
	Role     string `json:"role"`
	Aktif    *bool  `json:"aktif"`
}

func (f *formUser) cek(baru bool) string {
	f.Username = strings.ToLower(strings.TrimSpace(f.Username))
	f.Nama = strings.TrimSpace(f.Nama)
	switch {
	case baru && !polaUsername.MatchString(f.Username):
		return "Username 3-50 karakter: huruf kecil, angka, titik, atau garis bawah"
	case f.Nama == "" || len(f.Nama) > 100:
		return "Nama wajib diisi (maks. 100 karakter)"
	case f.Role != "admin" && f.Role != "user":
		return "Peran harus admin atau user"
	case (baru || f.Password != "") && len(f.Password) < 8:
		return "Password minimal 8 karakter"
	}
	return ""
}

func (s *server) tambahUser(c *fiber.Ctx) error {
	var f formUser
	if err := c.BodyParser(&f); err != nil {
		return gagal(c, 400, "Data tidak valid")
	}
	if msg := f.cek(true); msg != "" {
		return gagal(c, 400, msg)
	}
	hash, err := bcrypt.GenerateFromPassword([]byte(f.Password), bcrypt.DefaultCost)
	if err != nil {
		return err
	}
	_, err = s.db.Exec(`INSERT INTO users (username, nama, password_hash, role) VALUES (?, ?, ?, ?)`, f.Username, f.Nama, hash, f.Role)
	var me *mysql.MySQLError
	if errors.As(err, &me) && me.Number == 1062 {
		return gagal(c, 409, "Username sudah dipakai")
	}
	if err != nil {
		return err
	}
	return ok(c, nil)
}

func (s *server) ubahUser(c *fiber.Ctx) error {
	id, err := c.ParamsInt("id")
	if err != nil {
		return gagal(c, 400, "ID tidak valid")
	}
	var f formUser
	if err := c.BodyParser(&f); err != nil {
		return gagal(c, 400, "Data tidak valid")
	}
	if msg := f.cek(false); msg != "" {
		return gagal(c, 400, msg)
	}
	aktif := f.Aktif == nil || *f.Aktif
	if int64(id) == saya(c).ID && (!aktif || f.Role != "admin") {
		return gagal(c, 400, "Tidak bisa menonaktifkan atau menurunkan peran akun sendiri")
	}
	res, err := s.db.Exec(`UPDATE users SET nama = ?, role = ?, aktif = ? WHERE id = ?`, f.Nama, f.Role, aktif, id)
	if err != nil {
		return err
	}
	if n, _ := res.RowsAffected(); n == 0 {
		if _, err := s.userByID(int64(id)); errors.Is(err, sql.ErrNoRows) {
			return gagal(c, 404, "Pengguna tidak ditemukan")
		}
	}
	if f.Password != "" {
		hash, err := bcrypt.GenerateFromPassword([]byte(f.Password), bcrypt.DefaultCost)
		if err != nil {
			return err
		}
		if _, err := s.db.Exec(`UPDATE users SET password_hash = ? WHERE id = ?`, hash, id); err != nil {
			return err
		}
	}
	return ok(c, nil)
}

func (s *server) hapusUser(c *fiber.Ctx) error {
	id, err := c.ParamsInt("id")
	if err != nil {
		return gagal(c, 400, "ID tidak valid")
	}
	if int64(id) == saya(c).ID {
		return gagal(c, 400, "Tidak bisa menghapus akun sendiri")
	}
	if _, err := s.db.Exec(`DELETE FROM users WHERE id = ?`, id); err != nil {
		return err
	}
	return ok(c, nil)
}
