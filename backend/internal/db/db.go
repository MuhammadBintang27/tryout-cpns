// Package db membuka koneksi MySQL dan memastikan tabel ada.
package db

import (
	"database/sql"
	_ "embed"
	"fmt"
	"time"

	"github.com/go-sql-driver/mysql"
	"golang.org/x/crypto/bcrypt"
)

//go:embed schema.sql
var schemaSQL string

func Connect(dsnStr string) (*sql.DB, error) {
	dsn, err := mysql.ParseDSN(dsnStr)
	if err != nil {
		return nil, fmt.Errorf("DB_DSN tidak valid: %w", err)
	}
	dsn.ParseTime, dsn.Loc = true, time.Local
	conn, err := sql.Open("mysql", dsn.FormatDSN())
	if err != nil {
		return nil, err
	}
	conn.SetMaxOpenConns(20)
	conn.SetConnMaxLifetime(5 * time.Minute)
	if err := conn.Ping(); err != nil {
		return nil, fmt.Errorf("gagal terhubung ke MySQL: %w", err)
	}
	// skema memakai CREATE TABLE IF NOT EXISTS; multiStatements hanya untuk migrasi ini
	m := *dsn
	m.MultiStatements = true
	mdb, err := sql.Open("mysql", m.FormatDSN())
	if err != nil {
		return nil, err
	}
	defer mdb.Close()
	if _, err := mdb.Exec(schemaSQL); err != nil {
		return nil, fmt.Errorf("migrasi gagal: %w", err)
	}
	return conn, nil
}

// PastikanAdmin membuat akun admin pertama dari env bila belum ada admin sama sekali.
func PastikanAdmin(conn *sql.DB, username, password string) (bool, error) {
	var n int
	if err := conn.QueryRow(`SELECT COUNT(*) FROM users WHERE role = 'admin'`).Scan(&n); err != nil || n > 0 {
		return false, err
	}
	if username == "" || len(password) < 8 {
		return false, fmt.Errorf("belum ada admin: isi ADMIN_USERNAME dan ADMIN_PASSWORD (minimal 8 karakter)")
	}
	hash, err := bcrypt.GenerateFromPassword([]byte(password), bcrypt.DefaultCost)
	if err != nil {
		return false, err
	}
	_, err = conn.Exec(`INSERT INTO users (username, nama, password_hash, role) VALUES (?, 'Administrator', ?, 'admin')`, username, hash)
	return err == nil, err
}
