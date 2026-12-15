# ⚡ Quick Guide: Extracting Data from IRIS NITK

Since you can open IRIS NITK (`iris.nitk.ac.in`) in your browser, here are the **2 easiest ways** to grab the senior placement experiences without taking screenshots:

---

## Method 1: The 10-Second Page Save (Recommended)

1. Open **Google Chrome** on your computer and log into **[iris.nitk.ac.in](https://iris.nitk.ac.in)**.
2. Go to the **CDC / Placement / Interview Experiences** section.
3. Open the page listing the senior experiences or company debriefs.
4. Press **`Ctrl + S`** (Save Page As).
5. In the file save dialog:
   - Change "Save as type" to **"Webpage, HTML Only"** (or "Webpage, Complete").
   - Save the file inside this folder:  
     `c:\Users\bhanu\Downloads\Ruki\data extraction\`
6. (Optional) If there are multiple pages (e.g., Page 1, Page 2) or different companies, just press `Ctrl + S` on each page and save them with any name (like `page1.html`, `microsoft.html`, `amazon.html`).
7. Run our extractor script:
   ```powershell
   python "data extraction/iris_extractor.py"
   ```
   **Done!** It will automatically parse every single experience, question, CTC, and senior quote into Rukie's database!

---

## Method 2: The Network HAR Export (Gets All API Data in 1 Click)

1. Open Chrome DevTools by pressing **`F12`** (or right-click anywhere → **Inspect**).
2. Click on the **Network** tab at the top.
3. In IRIS, click on the **Placement Experiences** tab or browse through a few senior profiles.
4. In the Chrome Network tab, **Right-click** anywhere on the list of requests → select **"Save all as HAR with content"**.
5. Save the `.har` file directly into `c:\Users\bhanu\Downloads\Ruki\data extraction\`.
6. Run:
   ```powershell
   python "data extraction/iris_extractor.py"
   ```

---

## Method 3: Copy-Paste Raw Text

If you prefer copy-pasting:
- On any IRIS interview experience page, press **`Ctrl + A`** (select all) then **`Ctrl + C`** (copy).
- Open a text editor (Notepad or VS Code), paste it, and save it as `iris_notes.txt` inside `data extraction/`.
- The extractor will clean and parse it automatically!

