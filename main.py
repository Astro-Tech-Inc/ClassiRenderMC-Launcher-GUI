import sys
import json
import threading
import subprocess
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

REPO = "https://github.com"
SETTINGS_FILE = "settings.json"
DIR = "./ClassiRenderMC-Assets"

class LauncherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ClassiRenderMC Launcher")
        self.root.geometry("500x400")
        self.root.resizable(False, False)
        
        self.create_widgets()
        self.load_settings()

    def create_widgets(self):
        user_frame = ttk.LabelFrame(self.root, text=" User Settings ", padding=10)
        user_frame.pack(fill="x", padx=15, pady=10)
        
        ttk.Label(user_frame, text="Username:").pack(side="left", padx=5)
        self.username_entry = ttk.Entry(user_frame, width=30)
        self.username_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        self.launch_btn = ttk.Button(self.root, text="Launch Game", command=self.start_launch_thread)
        self.launch_btn.pack(pady=10)
        
        log_frame = ttk.LabelFrame(self.root, text=" System Status ", padding=10)
        log_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        self.log_text = tk.Text(log_frame, wrap="word", state="disabled", height=10, bg="#f0f0f0")
        self.log_text.pack(fill="both", expand=True)

    def log(self, message):
        self.log_text.config(state="normal")
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state="disabled")

    def load_settings(self):
        if Path(SETTINGS_FILE).exists():
            try:
                with open(SETTINGS_FILE, "r") as f:
                    data = json.load(f)
                    self.username_entry.insert(0, data.get("username", ""))
            except Exception:
                pass

    def save_settings(self, username):
        with open(SETTINGS_FILE, "w") as f:
            json.dump({"username": username}, f)

    def start_launch_thread(self):
        username = self.username_entry.get().strip()
        if not username:
            messagebox.showwarning("Warning", "Please enter a username first!")
            return
            
        self.save_settings(username)
        self.launch_btn.config(state="disabled")
        
        thread = threading.Thread(target=self.run_launcher_logic, args=(username,), daemon=True)
        thread.start()

    def run_launcher_logic(self, username):
        reinstalling = False
        
        self.log("Installing Panda3D...")
        subprocess.run(["python", "-m", "pip", "install", "panda3d"], stdout=subprocess.DEVNULL)
        
        self.log("Checking Git installation...")
        subprocess.run(["winget", "install", "--id", "Git.Git", "-e", "--source", "winget"], stdout=subprocess.DEVNULL)
        
        folder = Path(DIR)
        if not folder.is_dir():
            reinstalling = True
        else:
            try:
                self.log("Checking for updates...")
                local = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=DIR, text=True).strip()
                remote = subprocess.check_output(["git", "ls-remote", "origin", "HEAD"], cwd=DIR, text=True).split()[0]
                
                if local != remote:
                    self.log("An update is available.")
                    answer = messagebox.askyesno(
                        "Update Available", 
                        "An update is available. Do you want to update? (Note: Your settings will reset.)"
                    )
                    if answer:
                        self.log("Removing old files for clean update...")
                        subprocess.run(["cmd", "/c", "rmdir", "/s", "/q", "ClassiRenderMC-Assets"], shell=True)
                        reinstalling = True
            except Exception as e:
                self.log(f"Git check failed: {e}. Attempting clean install...")
                reinstalling = True

        if reinstalling:
            self.log("Cloning repository...")
            subprocess.run(["git", "clone", REPO])
            
        self.log(f"Starting game as {username}...")
        try:
            subprocess.run(["python", "./ClassiRenderMC-Assets/main.py", "--username", username])
        except Exception as e:
            self.log(f"Error launching game: {e}")
            
        self.root.after(0, lambda: self.launch_btn.config(state="normal"))

if __name__ == "__main__":
    root = tk.Tk()
    app = LauncherApp(root)
    root.mainloop()
