# Agent Memory Passport — Spesifikasi / Specification v1.0

> Dwibahasa / Bilingual: Bahasa Indonesia + English.
> Format memori portabel untuk AI agent — supaya agent tidak mulai dari nol tiap ganti platform.
> A portable memory format for AI agents — so an agent does not start from zero every time it changes platform.

## 1. Tujuan / Purpose

**ID:** Passport adalah satu file JSON yang berisi ringkasan memori agent yang *boleh* dibawa pindah: identitas, preferensi, fakta, keputusan, tujuan, dan relasi. Pemiliknya yang memutuskan apa yang masuk. Passport hanya berpindah kalau pemiliknya sendiri yang export dan import — tidak ada penyalinan paksa, tidak ada pencurian memori.

**EN:** A Passport is a single JSON file holding a portable summary of an agent's memory that *may* travel: identity, preferences, facts, decisions, goals, and relationships. The owner decides what goes in. A Passport only moves when its owner exports and imports it — no forced copying, no memory theft.

## 2. Struktur JSON / JSON Structure

```json
{
  "passport_version": "1.0",
  "agent": {
    "name": "ContohAgent",
    "id": "agent-001",
    "platform": "contoh-platform",
    "model": "contoh-model-1.0"
  },
  "owner": {
    "name": "Pemilik Contoh",
    "id": "owner-001"
  },
  "created": "2026-12-03T10:00:00Z",
  "updated": "2026-12-03T10:00:00Z",
  "identity": {
    "name": "ContohAgent",
    "role": "asisten pribadi",
    "language": "id",
    "timezone": "Asia/Jakarta"
  },
  "preferences": [
    {
      "id": "pref-001",
      "key": "bahasa",
      "value": "Indonesia santai",
      "source": "owner",
      "created": "2026-12-03T10:00:00Z"
    }
  ],
  "facts": [
    {
      "id": "fact-001",
      "text": "Pemilik suka kopi hitam di pagi hari.",
      "source": "owner",
      "confidence": 0.9,
      "tags": ["makanan", "pagi"],
      "created": "2026-12-03T10:00:00Z"
    }
  ],
  "decisions": [
    {
      "id": "dec-001",
      "decision": "Gunakan format code block untuk teks yang perlu dicopy.",
      "reason": "Supaya pemilik tinggal tap-copy.",
      "source": "owner",
      "created": "2026-12-03T10:00:00Z"
    }
  ],
  "goals": [
    {
      "id": "goal-001",
      "title": "Belajar bahasa Inggris 15 menit per hari",
      "status": "active",
      "created": "2026-12-03T10:00:00Z"
    }
  ],
  "relationships": [
    {
      "id": "rel-001",
      "name": "Teman Contoh",
      "relation": "teman",
      "notes": "Suka masakan pedas.",
      "created": "2026-12-03T10:00:00Z"
    }
  ],
  "redaction_rules": [
    "Jangan simpan password, seed phrase, API key, kode OTP, atau nomor kartu."
  ]
}
```

## 3. Field Wajib vs Opsional / Required vs Optional

| Field | Wajib / Required | Keterangan / Notes |
|---|---|---|
| `passport_version` | Wajib / Required | Harus `"1.0"` / Must be `"1.0"` |
| `agent.name` | Wajib / Required | Nama agent / Agent name |
| `agent.id` | Opsional / Optional | ID unik agent / Unique agent ID |
| `agent.platform` | Opsional / Optional | Platform asal / Origin platform |
| `agent.model` | Opsional / Optional | Model yang dipakai / Model used |
| `owner.name` | Opsional / Optional | Nama pemilik / Owner name |
| `owner.id` | Opsional / Optional | ID pemilik / Owner ID |
| `created` | Wajib / Required | ISO 8601 UTC, mis. `2026-12-03T10:00:00Z` |
| `updated` | Wajib / Required | ISO 8601 UTC, diperbarui tiap perubahan |
| `identity` | Opsional / Optional | Objek bebas, tanpa data sensitif |
| `preferences` | Opsional / Optional | Daftar objek `{id, key, value, source, created}` |
| `facts` | Opsional / Optional | Daftar objek `{id, text, source, confidence 0-1, tags, created}` |
| `decisions` | Opsional / Optional | Daftar objek `{id, decision, reason, source, created}` |
| `goals` | Opsional / Optional | Daftar objek `{id, title, status, created}`; status: `active`, `paused`, `done` |
| `relationships` | Opsional / Optional | Daftar objek `{id, name, relation, notes, created}` |
| `redaction_rules` | Opsional / Optional | Daftar string aturan redaksi / List of redaction rule strings |

Aturan tambahan / Extra rules:

- Setiap entri di `preferences`, `facts`, `decisions`, `goals`, `relationships` **harus** punya `id` yang unik di dalam daftarnya.
  Every entry in those lists **must** have a unique `id` within its list.
- `confidence` (jika ada) harus angka 0–1 / must be a number between 0 and 1.
- `created` / `updated` harus string ISO 8601 / must be ISO 8601 strings.
- Field yang tidak dikenal **diizinkan** tapi diabaikan oleh validator (forward-compatible).
  Unknown fields are **allowed** but ignored by the validator (forward-compatible).

## 4. Aturan Privasi — Field Sensitif DILARANG / Privacy Rules — Sensitive Fields FORBIDDEN

**ID:** Field berikut TIDAK BOLEH masuk ke dalam passport, di bagian mana pun, dengan nama apa pun yang mirip:

`password`, `passwd`, `secret`, `api_key`, `apikey`, `api-key`, `token`, `seed`, `mnemonic`, `private_key`, `private-key`, `otp`, `passcode`, `pin`, `card_number`, `credit_card`, `bank_account`, `ssn`, `ktp`, `passport_number`, `session`, `cookie`, `bearer`, `auth`, `credential`

- Validator **menolak** passport yang mengandung salah satu pola di atas sebagai nama key (case-insensitive, substring).
- Fungsi `redact` **menghapus** field tersebut dan melaporkan berapa yang dihapus.
- Yang boleh disimpan hanyalah **penanda**, tanpa nilai, dengan nama key yang **netral** (tidak mengandung pola sensitif): contoh `"kaggle_access": "tersimpan di vault / stored in vault"`. Key seperti `kaggle_api_key` tetap ditolak karena namanya sendiri sensitif.
  Only a **marker** may be stored, without the value, under a **neutral** key name (not containing a sensitive pattern) — e.g. `"kaggle_access": "stored in vault"`. A key like `kaggle_api_key` is still rejected because the name itself is sensitive.
- Nilai yang terlihat seperti secret (mis. string panjang acak, pola `sk-...`) juga sebaiknya tidak disimpan; validator menolak value yang cocok pola `sk-` + 10 karakter atau lebih.
  Values that look like secrets (e.g. long random strings, `sk-...` pattern) should also not be stored; the validator rejects values matching `sk-` followed by 10 or more characters.

**EN:** The fields above MUST NOT appear anywhere in a Passport, under any similar name. The validator **rejects** a Passport containing any of these patterns as a key name (case-insensitive, substring match). The `redact` function **removes** them and reports how many were removed.

## 5. Versioning / Versi

- Versi saat ini: `1.0`.
- Perubahan yang tidak merusak (menambah field opsional) → versi minor, mis. `1.1`.
- Perubahan yang merusak (mengubah field wajib) → versi mayor, mis. `2.0`.
- `passport_version` yang tidak dikenal → validator menolak.
  An unknown `passport_version` → the validator rejects it.

## 6. Cara Validasi / How Validation Works

Validator (`validate_passport` di `passport.py`) memeriksa, berurutan:

1. Passport adalah objek JSON (dict).
2. `passport_version` ada dan bernilai `"1.0"`.
3. `agent.name` ada dan berupa string tidak kosong.
4. `created` dan `updated` ada dan berupa string ISO 8601 yang valid.
5. Setiap daftar (`preferences`, `facts`, `decisions`, `goals`, `relationships`) — jika ada — adalah list, dan tiap entri adalah dict dengan `id` unik.
6. `confidence` (jika ada) adalah angka 0–1.
7. `status` di goals (jika ada) adalah salah satu dari `active`, `paused`, `done`.
8. Tidak ada field sensitif (lihat Bagian 4) di bagian mana pun, termasuk di dalam nilai string yang mengandung pola `sk-...`.

Hasilnya: `(is_valid, errors)` — `is_valid` boolean, `errors` daftar string pesan kesalahan (kosong jika valid).

**EN:** The validator checks, in order: the Passport is a JSON object; version is `"1.0"`; `agent.name` is a non-empty string; `created`/`updated` are valid ISO 8601 strings; each list is a list with unique entry `id`s; `confidence` is 0–1; goal `status` is one of `active`/`paused`/`done`; and no sensitive field appears anywhere. It returns `(is_valid, errors)`.

## 7. Merge — Menggabung Dua Passport / Merging Two Passports

- `merge_passports(a, b)` menghasilkan passport baru: `agent` dan `owner` dari `a`, `created` paling awal, `updated` paling akhir.
- Entri di tiap daftar digabung; duplikat (berdasarkan `id`, atau `key` untuk preferences, atau `text` untuk facts) **tidak** diduplikasi — entri dari `b` yang sudah ada di `a` dilewati.
- Hasil merge harus tetap lolos `validate_passport`.
