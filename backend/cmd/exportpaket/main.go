// Mengekspor isi paket try out tetap ke JSON {"paket":{"1":["id",...]}} supaya versi PHP
// memakai susunan yang persis sama (PRNG Go tidak ditiru di PHP). Jalankan ulang bila bank.json berubah.
package main

import (
	"encoding/json"
	"os"
	"strconv"

	"cpns/internal/bank"
)

func main() {
	b, err := bank.Load("data/bank.json")
	if err != nil {
		panic(err)
	}
	out := map[string][]string{}
	for p := 1; p <= b.JumlahPaket(); p++ {
		ids := []string{}
		for _, s := range b.SusunTryout(p) {
			ids = append(ids, s.ID)
		}
		out[strconv.Itoa(p)] = ids
	}
	json.NewEncoder(os.Stdout).Encode(map[string]any{"jumlah": b.JumlahPaket(), "paket": out})
}
