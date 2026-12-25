FaceScan
FaceScan is a Windows desktop app for learning how webcam face recognition works. Register your own face, run a scan, and review the results in a local SQLite database.

For learning only. A photo can fool the recognizer. Never use FaceScan to unlock a door or make workplace decisions.
របៀបប្រើប្រាស់
1. នៅលើ GitHub ចុច Code → Download ZIP។ ចុចកណ្ដុរស្ដាំលើឯកសារ ZIP ហើយជ្រើស Extract All។
2. បើកថតដែលមានឯកសារ app.py ហើយចុចពីរដងលើ Start.bat។ លើកដំបូង ត្រូវភ្ជាប់អ៊ីនធឺណិតដើម្បីដំឡើងកញ្ចប់កម្មវិធី។
3. ចុច Register face បញ្ចូលឈ្មោះហៅក្រៅ ហើយបញ្ជាក់ថាអ្នកយល់ព្រមឱ្យកម្មវិធីរក្សាទុករូបមុខរបស់អ្នក។ សូមចុះឈ្មោះតែមុខរបស់អ្នកប៉ុណ្ណោះ។
4. មើលកាមេរ៉ានៅកន្លែងដែលមានពន្លឺគ្រប់គ្រាន់។ ត្រូវប្រាកដថាមានតែអ្នកម្នាក់នៅក្នុងរូបភាព ហើយរង់ចាំរហូតដល់កម្មវិធីថតបាន ២០ សំណាក។
5. ចុច Scan face ដើម្បីសាកល្បង។ ចុច Scan history ដើម្បីមើលប្រវត្តិ ឬ Export CSV ដើម្បីរក្សាទុកប្រវត្តិជាឯកសារ។
6. ចុច Esc ដើម្បីបញ្ឈប់កាមេរ៉ា។ ដើម្បីលុបរូបមុខ និងប្រវត្តិដែលភ្ជាប់នឹងឈ្មោះរបស់អ្នក សូមជ្រើសឈ្មោះក្នុង Saved profiles ហើយចុច Delete selected profile។
សម្រាប់ការសិក្សាប៉ុណ្ណោះ។ រូបថតអាចបន្លំកម្មវិធីនេះបាន។ កុំប្រើកម្មវិធីនេះដើម្បីបើកទ្វារពិត ឬធ្វើការសម្រេចចិត្តនៅកន្លែងធ្វើការ។
Quick start on Windows
You'll need a webcam and 64-bit Python 3.12–3.14 with Tcl/Tk installed and Python on your PATH.
1. Choose Code → Download ZIP on GitHub. Extract the ZIP to a private folder where you can save files.
2. Open the folder containing app.py and double-click Start.bat. The first run creates .venv and downloads dependencies from PyPI. Once installed, the app can run offline.
3. Click Register face, enter a unique alias (1–40 characters), and confirm that you agree to store your face samples locally.
4. Stay alone in the frame, facing a light source. Keep your face about one third of the preview width. Tilt your head slightly as the app collects 20 samples.
5. Click Scan face for each attempt. Open Scan history to review results or export them as a CSV.
Press Esc or click Stop camera to cancel. Incomplete registrations are discarded. The camera stops after a result or a 45-second timeout. Timeouts do not appear in the history.
Run from VS Code or Command Prompt
Open the folder containing app.py. If you prefer to set up the project manually, run these commands in Command Prompt.
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m unittest -v
.venv\Scripts\python.exe app.py
In VS Code, use Python: Select Interpreter to choose .venv\Scripts\python.exe. If you have several Python versions installed, you can use py -3.12 -m venv .venv for the first command when Python 3.12 is available.
How a scan works
1. Detect. OpenCV's Haar cascade looks for one frontal face. The app checks size, brightness, and sharpness before converting the crop into a normalized 128 × 128 grayscale sample.
2. Match. The Local Binary Patterns Histograms (LBPH) recognizer compares the sample with saved profiles. A lower distance means a closer match. The default threshold of 48 is a distance, not an accuracy percentage.
3. Decide. Five consecutive matches for the same profile produce Access granted. Five consecutive unknown results produce Access denied. Losing the face or detecting multiple faces resets the count.
File	Purpose
app.py	Tkinter interface, webcam controls, and CSV export
engine.py	Face detection, matching, vote counting, and SQLite storage
test_engine.py	Tests for blank frames, registration, history, and consecutive votes
Start.bat	Windows setup and launch script
Privacy and deletion
FaceScan stores face samples, aliases, and timestamps without encryption in data/local.sqlite3. It does not upload frames or save images from unknown scans. Anyone who can open the app can add or delete profiles.
- Delete selected profile removes the selected profile's samples and linked events from the active database.
- Clear history removes all scan events and keeps registered profiles.
- To reset the app, close it and delete the data folder. Delete any exported CSVs and backups separately.
Keep personal data out of Git. The project's .gitignore excludes data/, .venv/, __pycache__/, and CSV files.
Troubleshooting
Problem	What to try
Camera unavailable	Close other camera apps, allow desktop camera access in Windows, and try camera 1 instead of 0.
Python cannot import cv2	Run the install command above, then launch the app with the same .venv interpreter.
Your face is rejected	Clean the lens, face the light, and move closer. If needed, register again under the same lighting.
The project stopped working after a move	Recreate only .venv in the new location and reinstall the dependencies. Keep data/ to preserve profiles.
