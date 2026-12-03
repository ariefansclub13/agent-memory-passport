"""Test Agent Memory Passport — jalankan: python3 test_passport.py
ID: Menguji create, add, export, import, validate, penolakan field sensitif, dan merge.
EN: Tests create, add, export, import, validate, sensitive-field rejection, and merge.
Harus exit 0 / Must exit 0.
"""

import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from passport import (
    add_decision,
    add_fact,
    add_goal,
    add_preference,
    add_relationship,
    create_passport,
    export_passport,
    import_passport,
    merge_passports,
    redact_passport,
    validate_passport,
)

PASSED = []


def check(name, condition):
    """Catat hasil satu pemeriksaan / Record one check result."""
    assert condition, f"GAGAL / FAILED: {name}"
    PASSED.append(name)
    print(f"  [PASS] {name}")


def main():
    print("=== Agent Memory Passport — Test ===")
    tmpdir = tempfile.mkdtemp()

    # 1. Buat passport / Create a passport
    print("1. create")
    p = create_passport("TestAgent", owner_name="Pemilik Tes", platform="tes-platform", model="tes-1.0")
    check("create mengembalikan dict", isinstance(p, dict))
    check("versi 1.0", p["passport_version"] == "1.0")
    check("agent.name benar", p["agent"]["name"] == "TestAgent")

    # 2. Tambah fact / preference / decision / goal / relationship
    print("2. add fact / preference / decision / goal / relationship")
    fid = add_fact(p, "Pemilik suka teh manis.", confidence=0.9, tags=["minuman"])
    check("add_fact mengembalikan id", isinstance(fid, str) and fid.startswith("fact-"))
    check("facts berisi 1 entri", len(p["facts"]) == 1)
    pid = add_preference(p, "bahasa", "Indonesia santai")
    check("add_preference mengembalikan id", pid.startswith("pref-"))
    did = add_decision(p, "Jawab singkat dan jelas.", reason="Pemilik suka jawaban ringkas.")
    check("add_decision mengembalikan id", did.startswith("dec-"))
    gid = add_goal(p, "Olahraga 3x seminggu", status="active")
    check("add_goal mengembalikan id", gid.startswith("goal-"))
    rid = add_relationship(p, "Teman Tes", "teman", notes="Suka bersepeda.")
    check("add_relationship mengembalikan id", rid.startswith("rel-"))

    # Preferensi yang sama diperbarui, bukan diduplikasi / Same preference updates, not duplicates
    add_preference(p, "bahasa", "Indonesia formal")
    check("preferensi sama tidak diduplikasi", len(p["preferences"]) == 1)
    check("nilai preferensi diperbarui", p["preferences"][0]["value"] == "Indonesia formal")

    # 3. Validate PASS
    print("3. validate")
    valid, errors = validate_passport(p)
    check("validate PASS", valid and errors == [])

    # 4. Export lalu import ulang / Export then re-import
    print("4. export + import")
    path = os.path.join(tmpdir, "passport-test.json")
    export_passport(p, path)
    check("file export ada", os.path.exists(path))
    p2 = import_passport(path)
    check("import mengembalikan passport yang sama", p2["agent"]["name"] == "TestAgent")
    check("import membawa fakta", len(p2["facts"]) == 1 and p2["facts"][0]["text"] == "Pemilik suka teh manis.")

    # 5. Contoh passport / Example passport validates
    print("5. example-passport.json")
    example_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "example-passport.json")
    ex = import_passport(example_path)
    check("example-passport.json valid", True)
    check("contoh berisi 2 fakta", len(ex["facts"]) == 2)
    check("contoh berisi 3 preferensi", len(ex["preferences"]) == 3)

    # 6. Field sensitif DITOLAK / Sensitive fields REJECTED
    print("6. penolakan field sensitif / sensitive-field rejection")
    try:
        add_preference(p, "api_key", "sk-1234567890abcdef")
        check("add_preference api_key ditolak", False)
    except ValueError:
        check("add_preference api_key ditolak", True)
    try:
        add_preference(p, "bahasa", "sk-1234567890abcdef")
        check("value mirip secret ditolak", False)
    except ValueError:
        check("value mirip secret ditolak", True)
    bad = create_passport("BadAgent")
    bad["identity"] = {"password": "rahasia123"}
    valid_bad, errors_bad = validate_passport(bad)
    check("validate menolak passport berisi password", not valid_bad and len(errors_bad) > 0)
    bad2 = create_passport("BadAgent2")
    bad2["facts"] = [{"id": "fact-x", "text": "kunci sk-abcdefghij123456", "confidence": 0.5}]
    valid_bad2, _ = validate_passport(bad2)
    check("validate menolak nilai sk-...", not valid_bad2)

    # 7. Redact menghapus field sensitif / Redact removes sensitive fields
    print("7. redact")
    dirty = create_passport("DirtyAgent")
    dirty["identity"] = {"nickname": "Si Tes", "api_key": "sk-1234567890abcdef", "token": "abc123"}
    dirty["facts"] = [{"id": "fact-1", "text": "Fakta bersih.", "confidence": 0.9}]
    cleaned, removed = redact_passport(dirty)
    check("redact menghapus 2 field sensitif", removed == 2)
    check("field sensitif sudah hilang", "api_key" not in cleaned["identity"] and "token" not in cleaned["identity"])
    check("field bersih tetap ada", cleaned["identity"].get("nickname") == "Si Tes")
    check("passport asli tidak berubah", "api_key" in dirty["identity"])
    valid_clean, _ = validate_passport(cleaned)
    check("hasil redact lolos validate", valid_clean)

    # 8. Merge dua passport / Merge two passports
    print("8. merge")
    a = create_passport("AgentA", owner_name="Pemilik A")
    add_fact(a, "Fakta A.", confidence=0.9)
    add_preference(a, "bahasa", "Indonesia")
    b = create_passport("AgentB", owner_name="Pemilik B")
    add_fact(b, "Fakta A.", confidence=0.9)  # duplikat teks — harus dilewati
    add_fact(b, "Fakta B.", confidence=0.8)
    add_preference(b, "bahasa", "Inggris")  # duplikat key — harus dilewati
    add_preference(b, "tema", "gelap")
    merged = merge_passports(a, b)
    check("merge menggabung fakta tanpa duplikat", len(merged["facts"]) == 2)
    check("merge menggabung preferensi tanpa duplikat key", len(merged["preferences"]) == 2)
    check("merge memakai agent dari a", merged["agent"]["name"] == "AgentA")
    valid_merged, _ = validate_passport(merged)
    check("hasil merge lolos validate", valid_merged)

    # 9. Validate menolak passport rusak / Validate rejects broken passports
    print("9. validate menolak yang rusak / rejects broken")
    check("versi salah ditolak", not validate_passport({"passport_version": "9.9"})[0])
    check("tanpa agent.name ditolak", not validate_passport({"passport_version": "1.0"})[0])
    dup = create_passport("DupAgent")
    dup["facts"] = [
        {"id": "fact-1", "text": "Satu.", "confidence": 0.5},
        {"id": "fact-1", "text": "Dua.", "confidence": 0.5},
    ]
    check("id duplikat ditolak", not validate_passport(dup)[0])
    bad_conf = create_passport("ConfAgent")
    bad_conf["facts"] = [{"id": "fact-1", "text": "X.", "confidence": 1.5}]
    check("confidence > 1 ditolak", not validate_passport(bad_conf)[0])

    print(f"\nSEMUA TES LOLOS / ALL TESTS PASSED: {len(PASSED)} pemeriksaan")
    return 0


if __name__ == "__main__":
    sys.exit(main())
