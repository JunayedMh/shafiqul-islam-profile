#!/usr/bin/env python3
"""Refresh data.json and photo.jpg from the public EMIS teacher directory.

The EMIS portal page (https://emis.gov.bd/EMIS/portalone) fills its teacher
table by POSTing an EIIN to /emis/Portal/GetTeacherDetails. That call needs no
login, so this script repeats it and keeps one teacher's public record.
"""
import json
import pathlib
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

EIIN = "103294"
EMP_ID = "00021726"  # PDS ID of MOHAMMAD SHAFIQUL ISLAM in the EMIS record
EXPECTED_NAME = "MOHAMMAD SHAFIQUL ISLAM"
API = "https://emis.gov.bd/emis/Portal/GetTeacherDetails"
BASE = "https://emis.gov.bd"
SOURCE = "https://emis.gov.bd/EMIS/portalone"
ROOT = pathlib.Path(__file__).resolve().parent

DESIG_EN = {
    "অধ্যাপক": "Professor",
    "সহযোগী অধ্যাপক": "Associate Professor",
    "সহকারী অধ্যাপক": "Assistant Professor",
    "প্রভাষক": "Lecturer",
}
SUBJ_EN = {"গণিত": "Mathematics"}
INSTITUTE_EN = "Brahmanbaria Government College"


def fetch_rows():
    body = urllib.parse.urlencode(
        {"instituteId": "", "EIIN": EIIN, "isTeacher": "1"}
    ).encode()
    req = urllib.request.Request(
        API,
        data=body,
        headers={
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "X-Requested-With": "XMLHttpRequest",
            "User-Agent": "Mozilla/5.0 (referee-profile refresher)",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        rows = json.loads(r.read().decode("utf-8"))
    if not isinstance(rows, list) or not rows:
        raise SystemExit("EMIS returned no rows")
    return rows


def pick(rows):
    for row in rows:
        if str(row.get("EmpId")) == EMP_ID:
            name = str(row.get("FullName", "")).strip().upper()
            if name != EXPECTED_NAME:
                raise SystemExit(f"EmpId {EMP_ID} is now {name!r}, expected {EXPECTED_NAME!r}")
            return row
    raise SystemExit(f"EmpId {EMP_ID} not found among {len(rows)} EMIS rows")


def clean_date(value):
    value = str(value or "").strip().strip("'")
    return "" if value.upper() == "NULL" else value


def main():
    rows = fetch_rows()
    prof = pick(rows)

    photo = re.search(r"src='([^']+)'", prof.get("Image") or "")
    photo_url = BASE + photo.group(1) if photo else ""

    desig_bn = prof.get("DesignationNameBn", "")
    subject_bn = prof.get("SubjectName", "")

    data = {
        "eiin": EIIN,
        "pds_id": EMP_ID,
        "name_en": prof["FullName"],
        "name_bn": prof.get("FullNameBn", ""),
        "designation_bn": desig_bn,
        "designation_en": DESIG_EN.get(desig_bn, ""),
        "subject_bn": subject_bn,
        "subject_en": SUBJ_EN.get(subject_bn, ""),
        "institute_bn": prof.get("InstituteInstituteNameInBangla", ""),
        "institute_en": INSTITUTE_EN,
        "bcs_batch": prof.get("BCSBatchEn", ""),
        "joining_date": clean_date(prof.get("JoiningDate")),
        "district_bn": prof.get("DistrictName", ""),
        "email": prof.get("Email", ""),
        "staff_count": len(rows),
        "source_url": SOURCE,
        "fetched_at": datetime.now(timezone(timedelta(hours=6))).strftime("%Y-%m-%d"),
    }

    if photo_url:
        req = urllib.request.Request(photo_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            img = r.read()
        if len(img) < 1000:
            raise SystemExit("photo download looks empty")
        (ROOT / "photo.jpg").write_bytes(img)

    (ROOT / "data.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("updated:", data["name_en"], "|", data["designation_bn"], "|", data["fetched_at"])


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # leave the last good files in place on any failure
        print("refresh failed:", exc, file=sys.stderr)
        sys.exit(1)
