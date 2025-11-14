import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import requests
import json
import time
import os
from PIL import Image, ImageTk

# File for saving history
HISTORY_FILE = os.path.join(os.path.dirname(__file__), "data", "history.json")


class ApiTesterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🧭 Mini API Tester Dashboard")
        self.geometry("1100x700")
        self.configure(bg="#e6eef5")

        # App icon (optional)
        try:
            icon_path = os.path.join("assets", "icons", "app_icon.png")
            if os.path.exists(icon_path):
                self.iconphoto(False, tk.PhotoImage(file=icon_path))
        except Exception as e:
            print("Icon error:", e)

        # Global style
        style = ttk.Style(self)
        style.configure("TEntry", fieldbackground="#f7fbff")
        style.configure("Send.TButton", background="#28a745", foreground="white", padding=6)
        style.map("Send.TButton", background=[("active", "#218838")])
        style.configure("Clear.TButton", background="#ffc107", foreground="black", padding=6)
        style.map("Clear.TButton", background=[("active", "#e0a800")])
        style.configure("Export.TButton", background="#007bff", foreground="white", padding=6)
        style.map("Export.TButton", background=[("active", "#0069d9")])

        # Build layout
        self._create_layout()
        self._create_sidebar()
        self._create_dashboard()
        self._load_history()

    # ------------------------------------------------
    # LAYOUT SETUP
    # ------------------------------------------------
    def _create_layout(self):
        # Root layout: sidebar + main content
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        # Sidebar frame
        self.sidebar = tk.Frame(self, bg="#344955", width=220)
        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.sidebar.grid_propagate(False)

        # Main content area
        self.main_content = tk.Frame(self, bg="#e6eef5")
        self.main_content.grid(row=0, column=1, sticky="nsew")
        self.main_content.grid_propagate(True)

    def _create_sidebar(self):
        tk.Label(self.sidebar, text="⚙️ API Tester", font=("Segoe UI", 16, "bold"),
                 fg="white", bg="#344955").pack(pady=25)

        # Sidebar buttons
        buttons = [
            ("🏠 Home", self._create_dashboard),
            ("🕒 History", self._show_history),
            ("⚙️ Settings", self._show_settings),
            ("❓ About", self._show_about)
        ]

        for text, cmd in buttons:
            btn = tk.Button(self.sidebar, text=text, command=cmd,
                            font=("Segoe UI", 11, "bold"),
                            fg="white", bg="#4a6572",
                            activebackground="#232f34", activeforeground="white",
                            relief="flat", bd=0, width=18, pady=8)
            btn.pack(pady=5)

    # ------------------------------------------------
    # DASHBOARD (MAIN CONTENT)
    # ------------------------------------------------
    def _clear_main_content(self):
        for widget in self.main_content.winfo_children():
            widget.destroy()

    def _create_dashboard(self):
        self._clear_main_content()

        # Header bar
        header = tk.Frame(self.main_content, bg="#ffffff", height=60)
        header.pack(fill=tk.X)
        tk.Label(header, text="Mini API Tester Dashboard", bg="#ffffff",
                 fg="#344955", font=("Segoe UI", 16, "bold")).pack(pady=10)

        # Request box
        req_frame = tk.LabelFrame(self.main_content, text="Request Box",
                                  bg="#dde8f0", fg="#333333",
                                  padx=10, pady=10, font=("Segoe UI", 10, "bold"))
        req_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(req_frame, text="URL:").grid(row=0, column=0, sticky=tk.W)
        self.url_var = tk.StringVar()
        ttk.Entry(req_frame, textvariable=self.url_var, width=70, style="TEntry").grid(row=0, column=1, sticky=tk.W)

        ttk.Label(req_frame, text="Method:").grid(row=0, column=2, sticky=tk.W, padx=(10, 0))
        self.method_var = tk.StringVar(value="GET")
        method_combo = ttk.Combobox(req_frame, textvariable=self.method_var,
                                    values=["GET", "POST", "PUT", "DELETE"],
                                    width=8, state="readonly")
        method_combo.grid(row=0, column=3, sticky=tk.W)

        ttk.Label(req_frame, text="Headers (JSON):").grid(row=1, column=0, sticky=tk.NW, pady=(8, 0))
        self.headers_text = tk.Text(req_frame, width=70, height=4, bg="#f7fbff")
        self.headers_text.grid(row=1, column=1, columnspan=3, sticky=tk.W, pady=(8, 0))

        ttk.Label(req_frame, text="Body (JSON/text):").grid(row=2, column=0, sticky=tk.NW, pady=(8, 0))
        self.body_text = tk.Text(req_frame, width=70, height=6, bg="#f7fbff")
        self.body_text.grid(row=2, column=1, columnspan=3, sticky=tk.W, pady=(8, 0))

        # Action buttons
        btn_frame = ttk.Frame(self.main_content)
        btn_frame.pack(fill=tk.X, padx=10, pady=8)
        ttk.Button(btn_frame, text="Send Request", command=self.send_request, style="Send.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Clear Fields", command=self.clear_fields, style="Clear.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Export Response", command=self.export_response, style="Export.TButton").pack(side=tk.LEFT, padx=5)

        # Response box
        resp_frame = ttk.Frame(self.main_content)
        resp_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.status_var = tk.StringVar(value="Status: ")
        ttk.Label(resp_frame, textvariable=self.status_var).pack(anchor=tk.W)
        ttk.Label(resp_frame, text="Response Headers:").pack(anchor=tk.W)
        self.resp_headers_text = tk.Text(resp_frame, width=90, height=6, bg="#ffffff")
        self.resp_headers_text.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(resp_frame, text="Response Body:").pack(anchor=tk.W)
        self.resp_body_text = tk.Text(resp_frame, width=90, height=12, bg="#ffffff")
        self.resp_body_text.pack(fill=tk.BOTH, expand=True)

        # Save box (footer)
        self._create_save_box()

    # ------------------------------------------------
    # OTHER SECTIONS
    # ------------------------------------------------
    def _show_history(self):
        self._clear_main_content()
        tk.Label(self.main_content, text="📜 Request History", font=("Segoe UI", 16, "bold"),
                 bg="#e6eef5", fg="#344955").pack(pady=15)

        self.history_listbox = tk.Listbox(self.main_content, height=20, bg="white", fg="#333333", font=("Segoe UI", 10))
        self.history_listbox.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        self.history_listbox.bind("<<ListboxSelect>>", self.on_history_select)
        self._refresh_history_listbox()

    def _show_settings(self):
        self._clear_main_content()
        tk.Label(self.main_content, text="⚙️ Settings", font=("Segoe UI", 16, "bold"),
                 bg="#e6eef5", fg="#344955").pack(pady=20)
        tk.Label(self.main_content, text="(Future enhancement area: Themes, Default headers, etc.)",
                 bg="#e6eef5", fg="#555555", font=("Segoe UI", 11)).pack(pady=5)

    def _show_about(self):
        self._clear_main_content()
        tk.Label(self.main_content, text="❓ About Mini API Tester", font=("Segoe UI", 16, "bold"),
                 bg="#e6eef5", fg="#344955").pack(pady=20)
        tk.Label(self.main_content, text="Created using Python + Tkinter.\nA simple dashboard for testing REST APIs.",
                 bg="#e6eef5", fg="#444444", font=("Segoe UI", 11)).pack(pady=5)

    # ------------------------------------------------
    # SAVE BOX
    # ------------------------------------------------
    def _create_save_box(self):
        save_frame = tk.Frame(self.main_content, bg="#344955", height=60)
        save_frame.pack(fill=tk.X, side=tk.BOTTOM)
        try:
            icon_path = os.path.join("assets", "icons", "save_icon.png")
            if os.path.exists(icon_path):
                icon_img = Image.open(icon_path).resize((22, 22))
                self.save_icon = ImageTk.PhotoImage(icon_img)
                save_btn = tk.Button(save_frame, image=self.save_icon, text=" Save Response",
                                     compound=tk.LEFT, font=("Segoe UI", 10, "bold"),
                                     bg="#28a745", fg="white", activebackground="#218838",
                                     relief="flat", padx=8, pady=4, command=self.export_response)
                save_btn.pack(pady=10)
            else:
                tk.Button(save_frame, text="💾 Save Response", bg="#28a745", fg="white",
                          font=("Segoe UI", 10, "bold"), relief="flat",
                          command=self.export_response).pack(pady=10)
        except Exception as e:
            print("Save icon error:", e)

    # ------------------------------------------------
    # CORE FUNCTIONALITY
    # ------------------------------------------------
    def clear_fields(self):
        self.url_var.set("")
        self.method_var.set("GET")
        self.headers_text.delete("1.0", tk.END)
        self.body_text.delete("1.0", tk.END)
        self.resp_headers_text.delete("1.0", tk.END)
        self.resp_body_text.delete("1.0", tk.END)
        self.status_var.set("Status: ")
        self.current_response = None

    def send_request(self):
        url = self.url_var.get().strip()
        method = self.method_var.get().strip().upper()
        raw_headers = self.headers_text.get("1.0", tk.END).strip()
        raw_body = self.body_text.get("1.0", tk.END).strip()

        if not url:
            messagebox.showerror("Error", "Please enter a URL.")
            return

        headers = {}
        if raw_headers:
            try:
                headers = json.loads(raw_headers)
            except json.JSONDecodeError:
                messagebox.showerror("Error", "Headers not valid JSON.")
                return

        body = None
        if raw_body:
            try:
                body = json.loads(raw_body)
            except json.JSONDecodeError:
                body = raw_body

        try:
            start = time.time()
            resp = requests.request(method, url, headers=headers,
                                    json=body if isinstance(body, dict) else None,
                                    data=None if isinstance(body, dict) else body)
            elapsed = time.time() - start

            self.status_var.set(f"Status: {resp.status_code}  Time: {elapsed:.3f}s")
            self.resp_headers_text.delete("1.0", tk.END)
            self.resp_headers_text.insert(tk.END, json.dumps(dict(resp.headers), indent=2))

            try:
                body_pretty = json.dumps(resp.json(), indent=2)
            except ValueError:
                body_pretty = resp.text

            self.resp_body_text.delete("1.0", tk.END)
            self.resp_body_text.insert(tk.END, body_pretty)

            self.current_response = {
                "url": url, "method": method, "headers": headers, "body": body,
                "response_status": resp.status_code,
                "response_headers": dict(resp.headers),
                "response_body": body_pretty, "time": elapsed,
                "timestamp": time.time()
            }

            self._add_to_history(self.current_response)
        except Exception as e:
            messagebox.showerror("Request Error", str(e))

    def export_response(self):
        if not hasattr(self, "current_response") or self.current_response is None:
            messagebox.showerror("Error", "No response to export.")
            return
        fpath = filedialog.asksaveasfilename(title="Save Response", defaultextension=".json",
                                             filetypes=[("JSON", "*.json"), ("Text", "*.txt")])
        if not fpath:
            return
        try:
            with open(fpath, "w", encoding="utf-8") as f:
                json.dump(self.current_response, f, indent=2)
            messagebox.showinfo("Exported", f"Response exported to:\n{fpath}")
        except Exception as e:
            messagebox.showerror("Export Error", str(e))

    # ------------------------------------------------
    # HISTORY MANAGEMENT
    # ------------------------------------------------
    def _load_history(self):
        self.history = []
        os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                    self.history = json.load(f)
            except Exception:
                self.history = []

    def _add_to_history(self, entry):
        self.history.insert(0, entry)
        self.history = self.history[:100]
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(self.history, f, indent=2)

    def _refresh_history_listbox(self):
        if hasattr(self, "history_listbox"):
            self.history_listbox.delete(0, tk.END)
            for idx, item in enumerate(self.history):
                display = f"{idx + 1}. {item['method']} {item['url']} → {item['response_status']}"
                self.history_listbox.insert(tk.END, display)

    def on_history_select(self, event):
        sel = self.history_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        entry = self.history[idx]
        self.url_var.set(entry["url"])
        self.method_var.set(entry["method"])
        self.headers_text.delete("1.0", tk.END)
        self.headers_text.insert(tk.END, json.dumps(entry.get("headers", {}), indent=2))
        self.body_text.delete("1.0", tk.END)
        self.body_text.insert(tk.END, json.dumps(entry.get("body", ""), indent=2))
        self.resp_headers_text.delete("1.0", tk.END)
        self.resp_headers_text.insert(tk.END, json.dumps(entry.get("response_headers", {}), indent=2))
        self.resp_body_text.delete("1.0", tk.END)
        self.resp_body_text.insert(tk.END, entry.get("response_body", ""))


if __name__ == "__main__":
    app = ApiTesterApp()
    app.mainloop()
