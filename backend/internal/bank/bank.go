// Package bank memuat bank soal hasil tools/extract.py dan menyusun serta menilai try out SKD.
package bank

import (
	"encoding/json"
	"fmt"
	"math/rand/v2"
	"os"
)

// Kategori diurutkan seperti urutan SKD.
var Kategori = []string{"TWK", "TIU", "TKP"}

// Komposisi soal dan nilai ambang batas SKD CPNS (PermenPANRB): 110 soal, 100 menit.
var (
	Komposisi    = map[string]int{"TWK": 30, "TIU": 35, "TKP": 45}
	PassingGrade = map[string]int{"TWK": 65, "TIU": 80, "TKP": 166}
)

const DurasiMenit = 100

type Soal struct {
	ID    string         `json:"id"`
	Q     string         `json:"q"`               // gambar soal
	P     string         `json:"p"`               // gambar pembahasan
	Kunci string         `json:"kunci,omitempty"` // TWK & TIU
	Skor  map[string]int `json:"skor,omitempty"`  // TKP: skor 1-5 per opsi
}

type Materi struct {
	ID    string `json:"id"`
	Judul string `json:"judul"`
	Soal  []Soal `json:"soal"`
}

type Bank struct {
	Materi map[string][]Materi // per kategori
	byID   map[string]soalKat
}

type soalKat struct {
	Soal
	Kat string
}

func Load(path string) (*Bank, error) {
	raw, err := os.ReadFile(path)
	if err != nil {
		return nil, err
	}
	b := &Bank{byID: map[string]soalKat{}}
	if err := json.Unmarshal(raw, &b.Materi); err != nil {
		return nil, fmt.Errorf("bank.json rusak: %w", err)
	}
	for _, k := range Kategori {
		for _, m := range b.Materi[k] {
			for _, s := range m.Soal {
				b.byID[s.ID] = soalKat{s, k}
			}
		}
	}
	return b, nil
}

func (b *Bank) CariMateri(id string) (Materi, string, bool) {
	for _, k := range Kategori {
		for _, m := range b.Materi[k] {
			if m.ID == id {
				return m, k, true
			}
		}
	}
	return Materi{}, "", false
}

type SoalTO struct {
	ID       string `json:"id"`
	Kategori string `json:"kategori"`
	Q        string `json:"q"`
}

// SusunTryout mengambil soal acak per kategori, merata ke semua materi supaya tiap topik ikut terwakili.
func (b *Bank) SusunTryout() []SoalTO {
	var out []SoalTO
	for _, k := range Kategori {
		pool := make([][]Soal, 0, len(b.Materi[k]))
		for _, m := range b.Materi[k] {
			s := append([]Soal(nil), m.Soal...)
			rand.Shuffle(len(s), func(i, j int) { s[i], s[j] = s[j], s[i] })
			pool = append(pool, s)
		}
		rand.Shuffle(len(pool), func(i, j int) { pool[i], pool[j] = pool[j], pool[i] })
		for n, i := 0, 0; n < Komposisi[k]; i++ {
			p := &pool[i%len(pool)]
			if len(*p) == 0 {
				if i > 10000 { // bank kosong
					break
				}
				continue
			}
			s := (*p)[0]
			*p = (*p)[1:]
			out = append(out, SoalTO{s.ID, k, s.Q})
			n++
		}
	}
	return out
}

type Detail struct {
	ID       string         `json:"id"`
	Kategori string         `json:"kategori"`
	Q        string         `json:"q"`
	P        string         `json:"p"`
	Jawab    string         `json:"jawab"`
	Kunci    string         `json:"kunci,omitempty"`
	Skor     map[string]int `json:"skor,omitempty"`
	Nilai    int            `json:"nilai"`
}

type Hasil struct {
	Nilai  map[string]int  `json:"nilai"`
	Lulus  map[string]bool `json:"lulus"`
	Total  int             `json:"total"`
	Benar  map[string]int  `json:"benar"`
	Detail []Detail        `json:"detail"`
}

// Nilai: TWK/TIU benar 5, salah/kosong 0. TKP skor opsi 1-5, kosong 0.
func (b *Bank) Nilai(ids []string, jawab map[string]string) (Hasil, error) {
	h := Hasil{Nilai: map[string]int{}, Lulus: map[string]bool{}, Benar: map[string]int{}}
	for _, id := range ids {
		s, ok := b.byID[id]
		if !ok {
			return h, fmt.Errorf("soal %q tidak ada", id)
		}
		j := jawab[id]
		d := Detail{ID: id, Kategori: s.Kat, Q: s.Q, P: s.P, Jawab: j, Kunci: s.Kunci, Skor: s.Skor}
		if s.Kat == "TKP" {
			d.Nilai = s.Skor[j]
		} else if j != "" && j == s.Kunci {
			d.Nilai = 5
			h.Benar[s.Kat]++
		}
		h.Nilai[s.Kat] += d.Nilai
		h.Total += d.Nilai
		h.Detail = append(h.Detail, d)
	}
	for _, k := range Kategori {
		h.Lulus[k] = h.Nilai[k] >= PassingGrade[k]
	}
	return h, nil
}
