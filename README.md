# shafiqul-islam-profile

One-page public record of **Mohammad Shafiqul Islam**, Associate Professor of
Mathematics, Brahmanbaria Government College (EIIN 103294) — built to be used
as a single "homepage" link for a referee field.

Live page: https://junayedmh.github.io/shafiqul-islam-profile/

## How it works

- `fetch_data.py` calls the same public endpoint the EMIS portal
  (`https://emis.gov.bd/EMIS/portalone`) uses to fill its teacher table:
  `POST https://emis.gov.bd/emis/Portal/GetTeacherDetails` with
  `EIIN=103294&isTeacher=1`, then keeps the row for PDS ID 00021726.
- It writes `data.json` and downloads the EMIS portrait to `photo.jpg`.
- `index.html` renders that JSON. A daily GitHub Action re-runs the script and
  commits any change.

## Refresh by hand

    python fetch_data.py

Source of the data: Education Management Information System (EMIS), DSHE,
Government of Bangladesh — public directory data.
