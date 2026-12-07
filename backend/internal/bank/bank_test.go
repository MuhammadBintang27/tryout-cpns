package bank

import (
	"os"
	"strings"
	"testing"
)

func contoh() *Bank {
	b := &Bank{Materi: map[string][]Materi{}, byID: map[string]soalKat{}}
	for _, k := range Kategori {
		for m := 0; m < 3; m++ {
			mt := Materi{ID: k + string(rune('a'+m))}
			for i := 0; i < 30; i++ {
				s := Soal{ID: mt.ID + "-" + string(rune('A'+i)), Kunci: "B"}
				if k == "TKP" {
					s = Soal{ID: s.ID, Skor: map[string]int{"A": 5, "B": 4, "C": 3, "D": 2, "E": 1}}
				}
				mt.Soal = append(mt.Soal, s)
				b.byID[s.ID] = soalKat{s, k}
			}
			b.Materi[k] = append(b.Materi[k], mt)
		}
	}
	return b
}

func TestSusunTryout(t *testing.T) {
	b := contoh()
	if b.JumlahPaket() != 2 { // TKP: 90 soal / 45
		t.Fatalf("jumlah paket %d, harus 2", b.JumlahPaket())
	}
	cek(t, b.SusunTryout(0))
	p1, p2 := b.SusunTryout(1), b.SusunTryout(2)
	cek(t, p1)
	cek(t, p2)
	if p1[0].ID != b.SusunTryout(1)[0].ID {
		t.Fatal("paket tetap harus sama setiap disusun")
	}
	seen := map[string]bool{}
	for _, s := range p1 {
		seen[s.ID] = true
	}
	for _, s := range p2 {
		if seen[s.ID] {
			t.Fatalf("soal %s ada di paket 1 dan 2", s.ID)
		}
	}
}

func cek(t *testing.T, to []SoalTO) {
	t.Helper()
	if len(to) != 110 {
		t.Fatalf("jumlah soal %d, harus 110", len(to))
	}
	seen, per := map[string]bool{}, map[string]int{}
	for _, s := range to {
		if seen[s.ID] {
			t.Fatalf("soal %s muncul dua kali", s.ID)
		}
		seen[s.ID] = true
		per[s.Kategori]++
	}
	for k, n := range Komposisi {
		if per[k] != n {
			t.Errorf("%s: %d soal, harus %d", k, per[k], n)
		}
	}
}

func TestNilai(t *testing.T) {
	b := contoh()
	h, err := b.Nilai([]string{"TWKa-A", "TWKa-B", "TIUa-A", "TKPa-A", "TKPa-B", "TKPa-C"},
		map[string]string{"TWKa-A": "B", "TWKa-B": "C", "TIUa-A": "B", "TKPa-A": "A", "TKPa-B": "E"})
	if err != nil {
		t.Fatal(err)
	}
	if h.Nilai["TWK"] != 5 || h.Nilai["TIU"] != 5 || h.Nilai["TKP"] != 6 || h.Total != 16 {
		t.Fatalf("nilai salah: %+v total %d", h.Nilai, h.Total)
	}
	if _, err := b.Nilai([]string{"palsu"}, nil); err == nil {
		t.Fatal("id palsu harus ditolak")
	}
}

// bank.json asli: setiap soal punya isi (gambar atau teks), pembahasan, dan kunci/skor.
func TestBankAsli(t *testing.T) {
	b, err := Load("../../data/bank.json")
	if err != nil {
		t.Fatal(err)
	}
	for k, ms := range b.Materi {
		for _, m := range ms {
			for _, s := range m.Soal {
				if (s.Q == "" && s.Teks == "") || (s.P == "" && s.Bahas == "") || (k != "TKP" && s.Kunci == "") || (k == "TKP" && len(s.Skor) == 0) {
					t.Errorf("soal %s tidak lengkap", s.ID)
				}
			}
		}
	}
	// tiap materi utama punya rangkuman; materi "(Part 2)" memakai rangkuman materi utamanya
	for _, ms := range b.Materi {
		for _, m := range ms {
			if _, err := os.Stat("../../data/rangkuman/" + m.ID + ".txt"); err != nil && !strings.HasSuffix(m.Judul, " (Part 2)") {
				t.Errorf("rangkuman %s (%s) belum ada", m.ID, m.Judul)
			}
		}
	}
	if m, _, ok := b.CariMateri("tiu22"); !ok || len(m.Soal) != 100 {
		t.Fatal("materi soal cerita numerik (tiu22) harus berisi 100 soal")
	}
	if m, _, ok := b.CariMateri("tiu23"); !ok || len(m.Soal) != 480 {
		t.Fatal("materi persamaan nilai (tiu23) harus berisi 480 soal")
	}
	if m, _, ok := b.CariMateri("twk06"); !ok || len(m.Soal) != 40 {
		t.Fatal("materi pilar negara (twk06) harus berisi 40 soal")
	}
	for _, id := range []string{"tkp01", "tkp02", "tkp03", "tkp04", "tkp05", "tkp06"} {
		if _, _, ok := b.CariMateri(id); !ok {
			t.Fatalf("materi %s tidak ada", id)
		}
	}
	for id, n := range map[string]int{"tiu07": 50, "tiu08": 50, "tiu09": 50, "tiu11": 60} {
		if m, _, ok := b.CariMateri(id); !ok || len(m.Soal) < n || m.Soal[0].Q == "" {
			t.Fatalf("materi bergambar %s harus berisi minimal %d soal", id, n)
		}
	}
	for _, id := range []string{"twk01", "twk02", "twk03", "twk04", "twk05"} {
		if m, _, ok := b.CariMateri(id); !ok || len(m.Soal) != 50 {
			t.Fatalf("materi %s harus berisi 50 soal", id)
		}
	}
	// soal gambar PDF dihapus (backup: cabang backup/berrel); cek paket kembali setelah soal TWK/TIU/TKP baru cukup
}
