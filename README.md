# Agent Memory Passport

**Format memori portabel untuk AI agent — satu file JSON yang boleh dibawa pindah antar platform.**
**A portable memory format for AI agents — one JSON file that may travel between platforms.**

> Dwibahasa / Bilingual: Bahasa Indonesia + English.
> Versi / Version: 1.0 · Lisensi / License: MIT · Dependensi / Dependencies: Python stdlib saja / only.
> Credit by LF (Last Friday).

## Ringkasan / Summary

Memory Passport adalah format standar (v1.0) untuk memori agent yang portabel. Isinya ringkasan yang *boleh* dibawa pindah: identitas, preferensi, fakta, keputusan, tujuan, dan relasi. Passport hanya berpindah kalau pemiliknya sendiri yang export dan import — tidak ada penyalinan paksa, tidak ada pencurian memori dari agent lain.

The Memory Passport is a standard format (v1.0) for portable agent memory. It holds a summary that *may* travel: identity, preferences, facts, decisions, goals, and relationships. A Passport only moves when its owner exports and imports it — no forced copying, no stealing memory from another agent.

## Kenapa berguna / Why it is useful

- Agent baru tidak perlu bertanya ulang semua hal dari nol — preferensi dan fakta penting sudah ada.
- Pemilik memegang kendali penuh: yang masuk passport hanya yang ia izinkan.
- Formatnya terbuka dan sederhana (JSON + Python stdlib saja), jadi agent apa pun bisa membaca dan menulisnya.

- A new agent does not have to re-ask everything from scratch — key preferences and facts are already there.
- The owner is fully in control: only what they allow goes into the Passport.
- The format is open and simple (JSON + Python stdlib only), so any agent can read and write it.

## Isi repo / Contents

| File | Isi / Contents |
|---|---|
| `index.html` | Landing/demo page — buka langsung di browser, tanpa server / Open directly in a browser, no server needed |
| `SPEC.md` | Spesifikasi lengkap v1.0 (ID + EN) / Full v1.0 specification |
| `passport.py` | Implementasi Python (stdlib saja) / Python implementation (stdlib only) |
| `example-passport.json` | Contoh passport valid (agent fiktif, bukan data asli) / Valid example Passport (fictional agent, not real data) |
| `test_passport.py` | Test runnable / Runnable tests |
| `README.md` | File ini / This file |
| `LICENSE` | Lisensi MIT / MIT License |

## Demo / Demo

Buka `index.html` di browser (klik dua kali, tanpa server). Halaman ini menampilkan apa itu Passport, contoh JSON yang bisa difilter per bagian, tiga langkah export/import, dan aturan privasi.

Open `index.html` in a browser (double-click, no server). The page shows what a Passport is, a filterable example JSON, the three export/import steps, and the privacy rules.

## Mulai cepat / Quick start

```python
from passport import (
    create_passport, add_fact, add_preference, add_decision,
    export_passport, import_passport, validate_passport,
    redact_passport, merge_passports,
)

# 1. Buat passport baru / Create a new Passport
p = create_passport("AgenSaya", owner_name="Pemilik Saya", platform="platform-saya")

# 2. Tambah isi / Add content
add_fact(p, "Pemilik suka kopi hitam di pagi hari.", confidence=0.9, tags=["pagi"])
add_preference(p, "bahasa", "Indonesia santai")
add_decision(p, "Gunakan code block untuk teks yang perlu dicopy.",
             reason="Supaya pemilik tinggal tap-copy.")

# 3. Validasi lalu export / Validate then export
valid, errors = validate_passport(p)
assert valid, errors
export_passport(p, "passport-saya.json")

# 4. Di platform lain, import / On another platform, import it
p2 = import_passport("passport-saya.json")

# 5. Gabung dua passport / Merge two Passports
gabungan = merge_passports(p, p2)

# 6. Bersihkan field sensitif kalau ada / Clean sensitive fields if any
bersih, jumlah_dihapus = redact_passport(p)
```

## Menjalankan test / Running the tests

```bash
cd agent-memory-passport
python3 test_passport.py
# Harus keluar: SEMUA TES LOLOS / ALL TESTS PASSED (35 pemeriksaan)
```

## Aturan privasi / Privacy rules

Password, seed phrase, API key, kode OTP, nomor kartu, dan sejenisnya **TIDAK BOLEH** masuk passport. Validator menolak passport yang mengandungnya, dan `redact_passport` menghapusnya. Yang boleh disimpan hanyalah penanda tanpa nilai, dengan key netral — contoh `"kaggle_access": "stored in vault"`.

Passwords, seed phrases, API keys, OTP codes, card numbers, and the like **MUST NOT** go into a Passport. The validator rejects any Passport containing them, and `redact_passport` removes them. Only a marker without a value may be stored, under a neutral key — e.g. `"kaggle_access": "stored in vault"`.

## Batasan jujur / Honest limitations

- Passport **bukan** pengganti memori internal agent — ia hanya ringkasan portabel yang dipilih pemiliknya.
- Passport tidak memverifikasi kebenaran fakta — `confidence` adalah klaim agent, bukan bukti.
- Pemilik tetap yang memutuskan apa yang boleh dibawa pindah; agent tidak boleh meng-export memori tanpa izin pemiliknya.
- Format v1.0 sederhana dan sengaja minimal; fitur lanjutan (enkripsi, tanda tangan, sinkronisasi) belum ada.

- A Passport is **not** a replacement for an agent's internal memory — it is only a portable summary chosen by the owner.
- A Passport does not verify the truth of facts — `confidence` is the agent's claim, not proof.
- The owner always decides what may travel; an agent must not export memory without the owner's permission.
- Format v1.0 is deliberately simple and minimal; advanced features (encryption, signing, sync) are not included yet.

## Lisensi / License

MIT — lihat `LICENSE`. Bebas dipakai, diubah, dan dibagikan, dengan tetap mencantumkan lisensi ini.

MIT — see `LICENSE`. Free to use, modify, and share, with this license notice kept.
