"""FaceScan desktop demo. Run with Start.bat on Windows."""
import csv
from pathlib import Path
from time import monotonic
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import cv2
from engine import Detector, Registry, Scan, SAMPLES, VOTES

BG, PANEL, INK, MINT = "#0b1424", "#15253b", "#eff6ff", "#57ebbb"


class App:
    def __init__(self, root):
        self.root = root
        root.title("FaceScan  /  Local access demo")
        root.configure(bg=BG, padx=20, pady=16)
        root.option_add("*Font", "{Segoe UI} 10")
        data = Path(__file__).resolve().parent / "data"
        data.mkdir(exist_ok=True)
        self.registry = Registry(data / "local.sqlite3")
        self.detector = Detector()
        self.cam = None
        self.scan = Scan()
        self.mode = None
        self.samples = []
        self.source = tk.StringVar(value="0")
        self.status = tk.StringVar(value="Register your face or scan an existing profile.")
        tk.Label(root, text="FaceScan   /   LOCAL DEMO", font=("Segoe UI", 17, "bold"),
                 bg=BG, fg=MINT).pack(anchor="w", pady=(0, 12))
        left = tk.Frame(root, bg=PANEL)
        left.pack(side="left", fill="both")
        right = tk.Frame(root, bg=BG)
        right.pack(side="left", padx=(16, 0), fill="both", expand=True)
        self.screen = tk.Canvas(left, width=560, height=420, bg="#07101c", highlightthickness=0)
        self.screen.pack()
        self.picture = self.screen.create_image(280, 210)
        self.caption = self.screen.create_text(280, 210, text="Camera off", fill=INK,
                                               font=("Segoe UI", 17))
        self.info = tk.Label(left, textvariable=self.status, fg=INK, bg=PANEL,
                             font=("Segoe UI", 12), wraplength=530, height=2)
        self.info.pack()
        self.progress = ttk.Progressbar(left, length=520)
        self.progress.pack(pady=(0, 12))
        bar = tk.Frame(right, bg=BG)
        bar.pack(fill="x")
        tk.Label(bar, text="Camera", fg=INK, bg=BG).pack(side="left")
        ttk.Combobox(bar, textvariable=self.source, values=("0","1","2","3"),
                     width=4, state="readonly").pack(side="right")
        def button(label, action, color=PANEL):
            tk.Button(right, text=label, command=action, bg=color,
                      fg=BG if color==MINT else INK, relief="flat", pady=5,
                      cursor="hand2").pack(fill="x", pady=(6, 0))
        button("Scan face", lambda: self.start("scan"), MINT)
        button("Register face", lambda: self.start("register"))
        button("Stop camera", self.stop)
        tk.Label(right, text="Saved profiles", bg=BG, fg=INK).pack(anchor="w", pady=(12,4))
        self.people = tk.Listbox(right, width=29, height=6, bg=PANEL, fg=INK,
                                 highlightthickness=0, relief="flat", exportselection=False)
        self.people.pack(fill="both", expand=True)
        self.refresh()
        button("Delete selected profile", self.delete)
        button("Scan history", self.history)
        tk.Label(right, text="Simulation only  •  No door control", bg=BG,
                 fg="#9aafc7").pack(pady=(10,0))
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.bind("<Escape>", lambda event: self.stop())
        root.after(50, self.tick)

    def refresh(self):
        self.people.delete(0, "end")
        for name in self.registry.names:
            self.people.insert("end", name)

    def stop(self, text="Camera off", color=INK):
        if self.cam is not None:
            self.cam.release()
        self.cam = self.mode = None
        self.samples.clear()
        self.scan.reset()
        self.screen.itemconfigure(self.picture, image="")
        self.photo = None
        self.screen.itemconfigure(self.caption, text="Camera off", fill=INK)
        self.progress["value"] = 0
        self.status.set(text)
        self.info.configure(fg=color)

    def start(self, mode):
        self.stop()
        if mode == "register":
            name = simpledialog.askstring("Register yourself",
                "Your name or alias (1–40 characters)\nOnly register your own face.")
            if not name:
                return
            self.name = name.strip()
            if not self.name or len(self.name)>40 or any(
                    self.name.casefold()==n.casefold() for n in self.registry.names):
                self.status.set("Choose a unique name of 1 to 40 characters.")
                return
            if not messagebox.askokcancel("Save face samples?",
                    "Save 20 unencrypted face crops on this computer?\n"
                    "Stay alone in view. Delete your profile to remove them."):
                return
        elif not self.registry.names:
            self.status.set("Click Register face first.")
            return
        self.status.set("Opening camera…")
        self.root.update_idletasks()
        self.cam = cv2.VideoCapture(int(self.source.get()))
        if not self.cam.isOpened():
            self.stop("Camera unavailable. Check permissions or try another number.")
            return
        self.mode = mode
        self.next_sample = 0
        self.deadline = monotonic() + 45
        self.progress["maximum"] = SAMPLES if mode=="register" else VOTES

    def tick(self):
        try:
            if self.cam is not None:
                self.frame()
        except Exception as exc:
            self.stop("Scan stopped")
            messagebox.showerror("FaceScan", str(exc))
        finally:
            self.root.after(45, self.tick)

    def frame(self):
        ok, raw = self.cam.read()
        if not ok:
            self.stop("Camera disconnected. Try again.")
            return
        now = monotonic()
        if now > self.deadline:
            self.stop("Timed out. Try again in good light.")
            return
        h, w = raw.shape[:2]
        scale = min(560/w, 420/h)
        frame = cv2.flip(cv2.resize(raw, (round(w*scale),round(h*scale))), 1)
        face, hint = self.detector.read(frame)
        self.photo = tk.PhotoImage(data=cv2.imencode(".png", frame)[1].tobytes(), format="png")
        self.screen.itemconfigure(self.caption, text="")
        self.screen.itemconfigure(self.picture, image=self.photo)
        if face is None:
            self.scan.reset()
            if self.mode == "scan":
                self.progress["value"] = 0
            self.status.set(hint)
            return
        if now < self.next_sample:
            return
        self.next_sample = now + 0.24
        if self.mode == "register":
            self.samples.append(face)
            n = len(self.samples)
            self.progress["value"] = n
            self.status.set(f"Saving {n} / {SAMPLES}   •   Slowly tilt your head a little")
            if n == SAMPLES:
                self.registry.register(self.name, self.samples)
                self.refresh()
                self.stop("Profile saved. Click Scan face to test it.", MINT)
        else:
            name = self.registry.match(face)
            done = self.scan.vote(name)
            self.progress["value"] = self.scan.count
            self.status.set(f"Checking face   •   {self.scan.count} / {VOTES}")
            if done:
                self.registry.log(name)
                result = "Access granted" if name else "Access denied"
                color = MINT if name else "#ff9389"
                self.stop(name or "Unknown face", color)
                self.screen.itemconfigure(self.caption, text=result + "  ·  Demo", fill=color)

    def delete(self):
        selected = self.people.curselection()
        if not selected:
            self.status.set("Select a profile first.")
            return
        self.stop()
        name = self.people.get(selected[0])
        if messagebox.askyesno("Delete profile", f"Delete {name}, face samples and linked logs?"):
            self.registry.remove(name)
            self.refresh()
            self.status.set("Profile deleted.")

    def history(self):
        self.stop()
        win = tk.Toplevel(self.root)
        win.title("Scan history  /  Local time")
        win.grab_set()
        table = ttk.Treeview(win, columns=("Time","Profile","Result"), show="headings")
        for key in table["columns"]:
            table.heading(key, text=key)
        table.pack(fill="both", expand=True)
        rows = self.registry.history()
        for stamp, name, result in rows:
            table.insert("", "end", values=(stamp,name or "Unknown",result))

        def export():
            path = filedialog.asksaveasfilename(parent=win, defaultextension=".csv",
                                                filetypes=[("CSV","*.csv")])
            if path:
                try:
                    with open(path, "w", encoding="utf-8-sig", newline="") as file:
                        writer = csv.writer(file)
                        writer.writerow(table["columns"])
                        for stamp, name, result in rows:
                            value = name or "Unknown"
                            if value.lstrip().startswith(("=", "+", "-", "@")):
                                value = "'" + value
                            writer.writerow((stamp, value, result))
                except OSError as exc:
                    messagebox.showerror("Export failed", str(exc), parent=win)

        def clear():
            if messagebox.askyesno("Clear history", "Delete all scan logs?", parent=win):
                self.registry.clear()
                win.destroy()
        ttk.Button(win, text="Export CSV", command=export).pack(side="left", padx=8,pady=8)
        ttk.Button(win, text="Clear history", command=clear).pack(side="right", padx=8)

    def close(self):
        self.stop()
        self.registry.db.close()
        self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    app = App(window)
    window.mainloop()
