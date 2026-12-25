# FaceScan | Python webcam project

Desktop learning demo for Windows, Python 3.12–3.14 (64-bit) with Tk, OpenCV and SQLite.

## របៀបប្រើប្រាស់

1. ចុច Extract All លើឯកសារ ZIP រួចបើកថត FaceScan។
2. ចុចពីរដងលើ Start.bat។ លើកដំបូងត្រូវភ្ជាប់អ៊ីនធឺណិតដើម្បីដំឡើង packages។
3. ចុច Register face បញ្ចូលឈ្មោះ ហើយយល់ព្រមរក្សាទុករូបមុខ។ មើលកាមេរ៉ា រហូតដល់ថតបាន ២០ សំណាក។
4. ចុច Scan face ដើម្បីសាកល្បង។ ចុច Scan history ដើម្បីមើលប្រវត្តិ។
5. ចុច Esc ដើម្បីបញ្ឈប់កាមេរ៉ា។ ជ្រើសឈ្មោះ រួចចុច Delete selected profile ដើម្បីលុបទិន្នន័យមុខ។

សម្រាប់សិក្សាប៉ុណ្ណោះ។ រូបថតអាចបន្លំកម្មវិធីនេះបាន។ កុំប្រើវាដើម្បីបើកទ្វារពិត។

## First run

Extract everything into a writable, private folder. Double-click Start.bat.
The first run creates .venv and installs dependencies from PyPI. Later runs work offline.
Register only yourself. Use a short alias. Stay alone in the frame in even light,
with your face about one third of the preview width. Keep looking forward and
tilt slightly during capture. Once saved, click Scan face for each attempt.
The camera closes after a result, cancellation or timeout. A timeout is not logged.

## VS Code and Command Prompt

Open the folder containing app.py. In a Command Prompt terminal run

    python -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    .venv\Scripts\python.exe -m unittest -v
    .venv\Scripts\python.exe app.py

Select .venv as your VS Code interpreter. If Python is missing, install 64-bit
Python from https://www.python.org/downloads/windows/ with Tcl/Tk and PATH enabled.
If using multiple versions, replace the first command with py -3.12 -m venv .venv
when Python 3.12 is installed. Recreate only .venv if you move the folder.

## How it works

- app.py controls the Tkinter interface and webcam. Stop camera cancels unfinished enrollment.
- engine.py finds a frontal face with OpenCV's built-in Haar cascade. It checks
  size, brightness and sharpness, then normalizes a grayscale crop to 128 by 128.
- Registry trains an LBPH recognizer on 20 crops per profile and rebuilds it
  from SQLite at startup and after profile changes. Lower distance means a closer
  texture match. LIMIT = 48 is a starting value, not an accuracy percentage.
- Scan requires five consecutive accepted samples with the same result. A missing
  face or multiple detected faces reset the vote. Five unknown votes log a denial.
- test_engine.py exercises storage, matching, blank input and vote resets.

## Limitations and privacy

This educational simulation cannot verify liveness. A photo can pass. It can
misidentify people or reject the same person under different lighting. Anyone
with access to the app can enroll or delete profiles. Never connect it to a
real lock or use it for workplace decisions.

Face crops, aliases and timestamps are unencrypted in data/local.sqlite3.
The app does not upload frames or save images of unknown scans. Delete selected
profile removes that person's samples and linked events from the active database.
Clear history removes all events. Close the app and remove the data folder for a
fresh start. Delete exported CSVs and backups separately. Keep data out of Git.

## Troubleshooting

- Camera unavailable? Close other camera apps, allow desktop camera access in
  Windows privacy settings, select camera 1 instead of 0 and try again.
- No match? Clean the lens, face a light source, move nearer and look straight.
  Delete your profile and register again in the same lighting.
- To check persistence, close and reopen after registration. Scan again, check
  history, export CSV, then delete your profile and verify the linked logs are gone.
