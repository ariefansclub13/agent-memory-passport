"""Agent Memory Passport v1.0 — implementasi / implementation.

ID: Format memori portabel untuk AI agent (stdlib Python saja).
EN: Portable memory format for AI agents (Python standard library only).

Passport hanya berpindah kalau pemiliknya sendiri yang export dan import.
A Passport only moves when its owner exports and imports it.
Lihat / See SPEC.md untuk spesifikasi lengkap / for the full specification.
"""

import copy
import json
import re
import uuid
from datetime import datetime, timezone

PASSPORT_VERSION = "1.0"

# Pola nama field sensitif — TIDAK BOLEH masuk passport.
# Sensitive field-name patterns — MUST NOT appear in a Passport.
SENSITIVE_PATTERNS = [
    "password", "passwd", "secret", "api_key", "apikey", "api-key",
    "token", "seed", "mnemonic", "private_key", "private-key",
    "otp", "passcode", "pin", "card_number", "credit_card",
    "bank_account", "ssn", "ktp", "passport_number",
    "session", "cookie", "bearer", "auth", "credential",
]

# Pola nilai yang terlihat seperti secret (mis. sk-...).
# Value pattern that looks like a secret (e.g. sk-...).
SECRET_VALUE_RE = re.compile(r"sk-[A-Za-z0-9]{10,}")

GOAL_STATUSES = ("active", "paused", "done")
LIST_SECTIONS = ("preferences", "facts", "decisions", "goals", "relationships")


def _now():
    """Waktu sekarang ISO 8601 UTC / Current time as ISO 8601 UTC."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _new_id(prefix):
    """Buat ID unik / Generate a unique ID."""
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def _is_sensitive_key(key):
    """Cek apakah nama key mengandung pola sensitif / Check if a key name matches a sensitive pattern."""
    lowered = str(key).lower()
    return any(pat in lowered for pat in SENSITIVE_PATTERNS)


def _find_sensitive(obj, path="$"):
    """Cari field sensitif di struktur apa pun / Find sensitive fields anywhere in a structure.

    ID: Mengembalikan daftar path yang sensitif (nama key atau nilai sk-...).
    EN: Returns a list of paths that are sensitive (key names or sk-... values).
    """
    found = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            child = f"{path}.{key}"
            if _is_sensitive_key(key):
                found.append(child)
            found.extend(_find_sensitive(value, child))
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            found.extend(_find_sensitive(item, f"{path}[{i}]"))
    elif isinstance(obj, str) and SECRET_VALUE_RE.search(obj):
        found.append(f"{path} (nilai mirip secret / secret-like value)")
    return found


def _touch(passport):
    """Perbarui updated / Update the updated timestamp."""
    passport["updated"] = _now()


def create_passport(agent_name, owner_name=None, platform=None, model=None):
    """Buat passport baru yang kosong / Create a new empty Passport.

    ID: agent_name wajib; owner_name, platform, model opsional.
    EN: agent_name is required; owner_name, platform, model are optional.
    """
    if not agent_name or not isinstance(agent_name, str):
        raise ValueError("agent_name wajib berupa string tidak kosong / agent_name must be a non-empty string")
    now = _now()
    passport = {
        "passport_version": PASSPORT_VERSION,
        "agent": {"name": agent_name},
        "created": now,
        "updated": now,
        "identity": {},
        "preferences": [],
        "facts": [],
        "decisions": [],
        "goals": [],
        "relationships": [],
        "redaction_rules": [
            "Jangan simpan password, seed phrase, API key, kode OTP, atau nomor kartu. / "
            "Do not store passwords, seed phrases, API keys, OTP codes, or card numbers."
        ],
    }
    if owner_name:
        passport["owner"] = {"name": owner_name}
    if platform:
        passport["agent"]["platform"] = platform
    if model:
        passport["agent"]["model"] = model
    return passport


def add_fact(passport, text, source="owner", confidence=1.0, tags=None):
    """Tambah fakta ke passport / Add a fact to the Passport.

    ID: text wajib; confidence 0-1; tags daftar string opsional.
    EN: text is required; confidence 0-1; tags is an optional list of strings.
    Mengembalikan / Returns: id fakta yang dibuat / the created fact id.
    """
    if not text or not isinstance(text, str):
        raise ValueError("text fakta wajib berupa string tidak kosong / fact text must be a non-empty string")
    if not 0 <= float(confidence) <= 1:
        raise ValueError("confidence harus 0-1 / confidence must be 0-1")
    entry = {
        "id": _new_id("fact"),
        "text": text,
        "source": source,
        "confidence": float(confidence),
        "tags": list(tags or []),
        "created": _now(),
    }
    passport.setdefault("facts", []).append(entry)
    _touch(passport)
    return entry["id"]


def add_preference(passport, key, value, source="owner"):
    """Tambah / perbarui preferensi / Add or update a preference.

    ID: key wajib; value boleh string/angka/boolean. Nilai sensitif ditolak.
    EN: key is required; value may be str/number/bool. Sensitive values are rejected.
    Mengembalikan / Returns: id preferensi / the preference id.
    """
    if not key or not isinstance(key, str):
        raise ValueError("key preferensi wajib berupa string tidak kosong / preference key must be a non-empty string")
    if _is_sensitive_key(key):
        raise ValueError(f"key '{key}' sensitif dan dilarang di passport / sensitive key, forbidden in a Passport")
    if isinstance(value, str) and SECRET_VALUE_RE.search(value):
        raise ValueError("value terlihat seperti secret dan dilarang / value looks like a secret, forbidden")
    prefs = passport.setdefault("preferences", [])
    for entry in prefs:
        if entry.get("key") == key:
            entry["value"] = value
            entry["source"] = source
            _touch(passport)
            return entry["id"]
    entry = {
        "id": _new_id("pref"),
        "key": key,
        "value": value,
        "source": source,
        "created": _now(),
    }
    prefs.append(entry)
    _touch(passport)
    return entry["id"]


def add_decision(passport, decision, reason="", source="owner"):
    """Tambah keputusan / Add a decision.

    ID: decision wajib; reason opsional.
    EN: decision is required; reason is optional.
    Mengembalikan / Returns: id keputusan / the decision id.
    """
    if not decision or not isinstance(decision, str):
        raise ValueError("decision wajib berupa string tidak kosong / decision must be a non-empty string")
    entry = {
        "id": _new_id("dec"),
        "decision": decision,
        "reason": reason,
        "source": source,
        "created": _now(),
    }
    passport.setdefault("decisions", []).append(entry)
    _touch(passport)
    return entry["id"]


def add_goal(passport, title, status="active"):
    """Tambah tujuan / Add a goal. Status: active, paused, atau / or done."""
    if not title or not isinstance(title, str):
        raise ValueError("title tujuan wajib berupa string tidak kosong / goal title must be a non-empty string")
    if status not in GOAL_STATUSES:
        raise ValueError(f"status harus salah satu dari {GOAL_STATUSES} / status must be one of {GOAL_STATUSES}")
    entry = {"id": _new_id("goal"), "title": title, "status": status, "created": _now()}
    passport.setdefault("goals", []).append(entry)
    _touch(passport)
    return entry["id"]


def add_relationship(passport, name, relation, notes=""):
    """Tambah relasi / Add a relationship."""
    if not name or not isinstance(name, str):
        raise ValueError("name relasi wajib berupa string tidak kosong / relationship name must be a non-empty string")
    entry = {
        "id": _new_id("rel"),
        "name": name,
        "relation": relation,
        "notes": notes,
        "created": _now(),
    }
    passport.setdefault("relationships", []).append(entry)
    _touch(passport)
    return entry["id"]


def export_passport(passport, path):
    """Export passport ke file JSON / Export the Passport to a JSON file.

    ID: Memvalidasi dulu; kalau tidak valid, gagal sebelum menulis.
    EN: Validates first; fails before writing if invalid.
    Mengembalikan / Returns: path yang ditulis / the written path.
    """
    valid, errors = validate_passport(passport)
    if not valid:
        raise ValueError("Passport tidak valid, export dibatalkan / Invalid Passport, export cancelled: " + "; ".join(errors))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(passport, f, ensure_ascii=False, indent=2)
    return path


def import_passport(path):
    """Import passport dari file JSON / Import a Passport from a JSON file.

    ID: Memvalidasi setelah dibaca; kalau tidak valid, raise ValueError.
    EN: Validates after reading; raises ValueError if invalid.
    Mengembalikan / Returns: dict passport / the Passport dict.
    """
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    valid, errors = validate_passport(data)
    if not valid:
        raise ValueError("Passport tidak valid / Invalid Passport: " + "; ".join(errors))
    return data


def validate_passport(passport):
    """Validasi passport sesuai SPEC.md / Validate a Passport per SPEC.md.

    Mengembalikan / Returns: (is_valid: bool, errors: list[str]).
    """
    errors = []
    if not isinstance(passport, dict):
        return False, ["passport harus berupa objek JSON / Passport must be a JSON object"]
    if passport.get("passport_version") != PASSPORT_VERSION:
        errors.append(f"passport_version harus '{PASSPORT_VERSION}' / must be '{PASSPORT_VERSION}'")
    agent = passport.get("agent")
    if not isinstance(agent, dict) or not agent.get("name") or not isinstance(agent.get("name"), str):
        errors.append("agent.name wajib berupa string tidak kosong / agent.name must be a non-empty string")
    for field in ("created", "updated"):
        value = passport.get(field)
        if not isinstance(value, str):
            errors.append(f"{field} wajib berupa string ISO 8601 / must be an ISO 8601 string")
        else:
            try:
                datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
            except ValueError:
                errors.append(f"{field} bukan format ISO 8601 yang valid / not a valid ISO 8601 format")
    for section in LIST_SECTIONS:
        items = passport.get(section)
        if items is None:
            continue
        if not isinstance(items, list):
            errors.append(f"{section} harus berupa list / must be a list")
            continue
        seen = set()
        for entry in items:
            if not isinstance(entry, dict):
                errors.append(f"entri di {section} harus berupa objek / entries in {section} must be objects")
                continue
            entry_id = entry.get("id")
            if not entry_id:
                errors.append(f"entri di {section} wajib punya id / entries in {section} must have an id")
            elif entry_id in seen:
                errors.append(f"id duplikat di {section}: {entry_id} / duplicate id in {section}: {entry_id}")
            else:
                seen.add(entry_id)
        if section == "facts":
            for entry in items:
                if isinstance(entry, dict) and "confidence" in entry:
                    try:
                        if not 0 <= float(entry["confidence"]) <= 1:
                            errors.append("confidence harus 0-1 / confidence must be 0-1")
                    except (TypeError, ValueError):
                        errors.append("confidence harus angka / confidence must be a number")
        if section == "goals":
            for entry in items:
                if isinstance(entry, dict) and entry.get("status") not in GOAL_STATUSES:
                    errors.append(f"status goal harus salah satu dari {GOAL_STATUSES} / goal status must be one of {GOAL_STATUSES}")
    for bad in _find_sensitive(passport):
        errors.append(f"field sensitif ditemukan: {bad} / sensitive field found: {bad}")
    return (len(errors) == 0), errors


def redact_passport(passport):
    """Hapus field sensitif dari passport / Remove sensitive fields from a Passport.

    ID: Mengembalikan (passport_bersih, jumlah_yang_dihapus). Passport asli tidak diubah.
    EN: Returns (cleaned_passport, removed_count). The original Passport is unchanged.
    """
    cleaned = copy.deepcopy(passport)
    removed = [0]

    def _clean(obj):
        if isinstance(obj, dict):
            for key in list(obj.keys()):
                if _is_sensitive_key(key):
                    del obj[key]
                    removed[0] += 1
                else:
                    _clean(obj[key])
        elif isinstance(obj, list):
            for item in obj:
                _clean(item)

    _clean(cleaned)
    return cleaned, removed[0]


def merge_passports(a, b):
    """Gabung dua passport tanpa duplikat / Merge two Passports without duplicates.

    ID: agent/owner dari a; created paling awal; updated paling akhir.
    EN: agent/owner from a; earliest created; latest updated.
    Mengembalikan / Returns: passport gabungan baru / the new merged Passport.
    """
    merged = copy.deepcopy(a)
    merged["created"] = min(a.get("created", ""), b.get("created", ""))
    merged["updated"] = max(a.get("updated", ""), b.get("updated", ""))
    for section in LIST_SECTIONS:
        existing = merged.setdefault(section, [])
        if section == "preferences":
            seen_keys = {e.get("key") for e in existing if isinstance(e, dict)}
            for entry in b.get(section, []):
                if entry.get("key") not in seen_keys:
                    existing.append(copy.deepcopy(entry))
                    seen_keys.add(entry.get("key"))
        elif section == "facts":
            seen_texts = {e.get("text") for e in existing if isinstance(e, dict)}
            for entry in b.get(section, []):
                if entry.get("text") not in seen_texts:
                    existing.append(copy.deepcopy(entry))
                    seen_texts.add(entry.get("text"))
        else:
            seen_ids = {e.get("id") for e in existing if isinstance(e, dict)}
            for entry in b.get(section, []):
                if entry.get("id") not in seen_ids:
                    existing.append(copy.deepcopy(entry))
                    seen_ids.add(entry.get("id"))
    valid, errors = validate_passport(merged)
    if not valid:
        raise ValueError("Hasil merge tidak valid / Merged Passport is invalid: " + "; ".join(errors))
    return merged
