import customtkinter as ctk
from tkinter import messagebox
from cryptography.fernet import Fernet
import os
import pyperclip
import hashlib
import sys


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# --- LOGIKA ÉS TITKOSÍTÁS ---
class CryptoManager:
    def __init__(self):
        self.key_file = "secret.key"
        self.data_file = "vault.db"
        self.pass_file = "master.hash"
        self.key = self.load_or_generate_key()
        self.fernet = Fernet(self.key)


    def load_or_generate_key(self):
        if not os.path.exists(self.key_file):
            key = Fernet.generate_key()
            with open(self.key_file, "wb") as f:
                f.write(key)
        return open(self.key_file, "rb").read()

    def check_master_password(self, password):
        h = hashlib.sha256(password.encode()).hexdigest()
        if not os.path.exists(self.pass_file):
            with open(self.pass_file, "w") as f:
                f.write(h)
            return True
        with open(self.pass_file, "r") as f:
            stored_h = f.read()
        return h == stored_h

    def save_data(self, category, site, user, pw):
        raw_string = f"{category}||{site}||{user}||{pw}"
        encrypted = self.fernet.encrypt(raw_string.encode())
        with open(self.data_file, "ab") as f:
            f.write(encrypted + b"\n")

    def load_all_data(self):
        decrypted_list = []
        if os.path.exists(self.data_file):
            with open(self.data_file, "rb") as f:
                for line in f:
                    try:
                        if not line.strip(): continue
                        decrypted = self.fernet.decrypt(line.strip()).decode()
                        parts = decrypted.split("||")
                        if len(parts) == 4:
                            decrypted_list.append(parts)
                    except: continue
        return decrypted_list

    def delete_entry(self, index_to_del):
        data = self.load_all_data()
        if 0 <= index_to_del < len(data):
            del data[index_to_del]
            with open(self.data_file, "wb") as f:
                for item in data:
                    raw_string = "||".join(item)
                    encrypted = self.fernet.encrypt(raw_string.encode())
                    f.write(encrypted + b"\n")

# --- FŐ ALKALMAZÁS ---
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.crypto = CryptoManager()
        self.title("AetherPassVault")
        self.geometry("1100x800")

        icon_path = resource_path("icon.ico")
        try:
            self.wm_iconbitmap(icon_path)
        except:
            pass

        ctk.set_appearance_mode("dark")
        self.purple_color = "#702cf6"
        self.accent_color = "#bf5af2"
        self.bg_color = "#0a0a0c"
        self.configure(fg_color=self.bg_color)
        
        self.show_login()

    def show_login(self):
        self.login_frame = ctk.CTkFrame(self, width=400, height=450, corner_radius=30, border_width=2, border_color=self.purple_color, fg_color="#121217")
        self.login_frame.place(relx=0.5, rely=0.5, anchor="center")
        self.login_frame.pack_propagate(False)
        
        ctk.CTkLabel(self.login_frame, text="⚡", font=("Arial", 70), text_color=self.accent_color).pack(pady=(40, 5))
        ctk.CTkLabel(self.login_frame, text="AetherPassVault", font=("Impact", 32), text_color=self.purple_color).pack(pady=5)
        ctk.CTkLabel(self.login_frame, text="ENTER SYSTEM", font=("Consolas", 14), text_color="gray").pack(pady=5)
        
        self.master_entry = ctk.CTkEntry(self.login_frame, placeholder_text="Password", show="*", width=300, height=50, corner_radius=15, fg_color="#1a1a24", border_color=self.purple_color)
        self.master_entry.pack(pady=25)
        self.master_entry.bind("<Return>", lambda e: self.login())
        
        ctk.CTkButton(self.login_frame, text="ACCESS GRANTED", command=self.login, width=250, height=50, font=("Arial", 16, "bold"), fg_color=self.purple_color, hover_color=self.accent_color, corner_radius=15).pack(pady=10)

    def login(self):
        if self.crypto.check_master_password(self.master_entry.get()):
            self.login_frame.destroy()
            self.setup_main_ui()
        else:
            messagebox.showerror("DENIED", "INCORRECT MASTER KEY")

    def setup_main_ui(self):
        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color="#121217", border_width=1, border_color="#1a1a24")
        self.sidebar.pack(side="left", fill="y")
        
        ctk.CTkLabel(self.sidebar, text="Aether", font=("Impact", 35), text_color=self.purple_color).pack(pady=(50, 0))
        ctk.CTkLabel(self.sidebar, text="PassVault", font=("Impact", 35), text_color=self.purple_color).pack(pady=(0, 50))

        # Main Container
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(side="right", fill="both", expand=True, padx=40, pady=30)

        # Input Area (Glassmorphism look)
        self.add_box = ctk.CTkFrame(self.main_container, corner_radius=25, fg_color="#121217", border_width=1, border_color=self.purple_color)
        self.add_box.pack(fill="x", pady=(0, 30))
        
        input_grid = ctk.CTkFrame(self.add_box, fg_color="transparent")
        input_grid.pack(padx=25, pady=25, fill="x")

        # Styles for inputs
        input_style = {"height": 45, "fg_color": "#1a1a24", "border_color": "#2a2a35", "corner_radius": 12}
        
        self.e_site = ctk.CTkEntry(input_grid, placeholder_text="Site / Game", **input_style)
        self.e_site.grid(row=0, column=0, padx=8, sticky="ew")
        
        self.e_user = ctk.CTkEntry(input_grid, placeholder_text="Username / Email", **input_style)
        self.e_user.grid(row=0, column=1, padx=8, sticky="ew")
        
        self.e_pw = ctk.CTkEntry(input_grid, placeholder_text="Password", show="*", **input_style)
        self.e_pw.grid(row=0, column=2, padx=8, sticky="ew")
        
        self.c_var = ctk.StringVar(value="Gaming")
        self.c_menu = ctk.CTkOptionMenu(input_grid, values=["Gaming", "Social", "Work", "Other"], variable=self.c_var, height=45, fg_color=self.purple_color, button_color=self.purple_color, dropdown_fg_color="#121217")
        self.c_menu.grid(row=0, column=3, padx=8)

        ctk.CTkButton(self.add_box, text="+ SAVE TO VAULT", fg_color=self.purple_color, hover_color=self.accent_color, height=45, font=("Arial", 14, "bold"), corner_radius=15, command=self.add_entry).pack(pady=(0, 25))
        input_grid.grid_columnconfigure((0,1,2), weight=1)

        # Search Bar
        self.search = ctk.CTkEntry(self.main_container, placeholder_text="SEARCH DATABASE...", height=55, corner_radius=25, fg_color="#121217", border_color=self.purple_color, font=("Consolas", 14))
        self.search.pack(fill="x", pady=15)
        self.search.bind("<KeyRelease>", lambda e: self.refresh_list())

        # Scrollable List
        self.scroll = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True)
        self.refresh_list()

    def add_entry(self):
        s, u, p = self.e_site.get(), self.e_user.get(), self.e_pw.get()
        if s and u and p:
            self.crypto.save_data(self.c_var.get(), s, u, p)
            self.e_site.delete(0, 'end'); self.e_user.delete(0, 'end'); self.e_pw.delete(0, 'end')
            self.refresh_list()
        else:
            messagebox.showwarning("ERROR", "ALL FIELDS REQUIRED")

    def refresh_list(self):
        for w in self.scroll.winfo_children(): w.destroy()
        data = self.crypto.load_all_data()
        term = self.search.get().lower()

        for i, item in enumerate(data):
            if term and term not in item[1].lower(): continue
            
            card = ctk.CTkFrame(self.scroll, height=90, corner_radius=20, fg_color="#121217", border_width=1, border_color="#1a1a24")
            card.pack(fill="x", pady=10, padx=5)
            card.pack_propagate(False)
            
            # Left Info
            txt_frame = ctk.CTkFrame(card, fg_color="transparent")
            txt_frame.pack(side="left", padx=30)
            
            lbl_site = ctk.CTkLabel(txt_frame, text=item[1].upper(), font=("Arial", 18, "bold"), text_color=self.accent_color)
            lbl_site.pack(anchor="w")
            
            lbl_user = ctk.CTkLabel(txt_frame, text=item[2], font=("Consolas", 12), text_color="gray")
            lbl_user.pack(anchor="w")
            
            # Action Buttons
            btn_frame = ctk.CTkFrame(card, fg_color="transparent")
            btn_frame.pack(side="right", padx=20)

            ctk.CTkButton(btn_frame, text="USER", width=80, height=35, fg_color="#2a2a35", hover_color=self.purple_color, command=lambda u=item[2]: pyperclip.copy(u)).pack(side="left", padx=5)
            ctk.CTkButton(btn_frame, text="PASS", width=80, height=35, fg_color=self.purple_color, hover_color=self.accent_color, command=lambda p=item[3]: pyperclip.copy(p)).pack(side="left", padx=5)
            ctk.CTkButton(btn_frame, text="X", width=40, height=35, fg_color="#441111", hover_color="#aa2222", command=lambda idx=i: self.delete_entry(idx)).pack(side="left", padx=(15, 0))

    def delete_entry(self, index):
        if messagebox.askyesno("DELETE", "PURGE THIS DATA?"):
            self.crypto.delete_entry(index)
            self.refresh_list()

if __name__ == "__main__":
    app = App()
    app.mainloop()