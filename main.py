import sqlite3
import customtkinter as ctk
from tkinter import messagebox

# ==========================================
# DATABASE UTILITY FUNCTIONS (DATABASE LAYER)
# ==========================================
def buat_koneksi():
    conn = sqlite3.connect('bioskop.db')
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def inisialisasi_database_bioskop():
    with buat_koneksi() as conn:
        cursor = conn.cursor()
        
        # PAKSA RESET: Hapus tabel lama agar data film baru dari Selvi langsung masuk!
        cursor.execute("DROP TABLE IF EXISTS tickets;")
        cursor.execute("DROP TABLE IF EXISTS schedules;")
        cursor.execute("DROP TABLE IF EXISTS movies;")
        cursor.execute("DROP TABLE IF EXISTS studios;")
        
        # 1. Tabel Movies
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            genre TEXT,
            duration INTEGER
        );""")
        
        # 2. Tabel Studios
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS studios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            studio_name TEXT NOT NULL,
            capacity INTEGER
        );""")
        
        # 3. Tabel Schedules (Relasi ke Movies & Studios)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id INTEGER,
            studio_id INTEGER,
            show_time TEXT NOT NULL,
            price INTEGER NOT NULL,
            FOREIGN KEY (movie_id) REFERENCES movies (id) ON DELETE CASCADE,
            FOREIGN KEY (studio_id) REFERENCES studios (id) ON DELETE CASCADE
        );""")
        
        # 4. Tabel Tickets (Relasi ke Schedules)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            schedule_id INTEGER,
            seat_number TEXT NOT NULL,
            customer_name TEXT NOT NULL,
            FOREIGN KEY (schedule_id) REFERENCES schedules (id) ON DELETE CASCADE
        );""")
        
        # INPUT DATA BARU: Otomatis masuk tanpa peduli database lama
        cursor.executemany("INSERT INTO movies VALUES (?,?,?,?)", [
            (1, 'AVATAR FIRE AND ASH', 'Sci-Fi', 160),
            (2, 'KKN DI DESA PENARI', 'Horor', 130),
            (3, 'HARRY POTTER AND THE SECRETS STONE', 'Fantasy', 152),
            (4, 'AGAK LAEN', 'Komedi', 115),
            (5, 'LOVE IN PARIS', 'Romance', 110)
        ])
        cursor.executemany("INSERT INTO studios VALUES (?,?,?)", [
            (1, 'Studio 1 IMAX', 50),
            (2, 'Studio 2 Reguler', 40),
            (3, 'Studio Premiere VIP', 20)
        ])
        cursor.executemany("INSERT INTO schedules VALUES (?,?,?,?,?)", [
            (1, 1, 1, '14:00 WITA', 50000),
            (2, 2, 2, '16:30 WITA', 35000),
            (3, 3, 1, '19:00 WITA', 50000),
            (4, 4, 2, '17:30 WITA', 35000),
            (5, 5, 3, '21:00 WITA', 75000)
        ])
        cursor.executemany("INSERT INTO tickets VALUES (?,?,?,?)", [
            (1, 4, 'B12', 'SELVI'),
            (2, 2, 'C5', 'NANA')
        ])
        conn.commit()

# ==========================================
# APPLICATION GUI LAYER (CUSTOMTKINTER)
# ==========================================
class BioskopSelvi(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Kasir Selvi Cinema XXI - Ultra Clean v4.0")
        self.geometry("1150x780")
        ctk.set_appearance_mode("dark")
        
        # Judul Utama Aplikasi Selvi
        ctk.CTkLabel(self, text="🍿 SELVI CINEMA KASIR SYSTEM (POS)", font=("Arial", 24, "bold"), text_color="#8a2be2").pack(pady=15)
        
        # Container Main Layout
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=20, pady=5)
        
        # Sisi Kiri (Form Input & Struk)
        left_panel = ctk.CTkFrame(main_container, fg_color="transparent")
        left_panel.pack(side="left", fill="both", expand=True, padx=5)
        
        # LANGKAH 1: Pencarian Film
        f_cari = ctk.CTkFrame(left_panel)
        f_cari.pack(fill="x", pady=5)
        ctk.CTkLabel(f_cari, text="🔍 Langkah 1: Cek Jadwal Film", font=("Arial", 13, "bold")).pack(anchor="w", padx=15, pady=5)
        
        self.ent_cari = ctk.CTkEntry(f_cari, placeholder_text="Ketik nama film atau genre...", width=280)
        self.ent_cari.pack(side="left", padx=15, pady=10)
        
        ctk.CTkButton(f_cari, text="Cari (JOIN)", fg_color="#2ecc71", text_color="#000000", font=("Arial", 12, "bold"), command=self.cari_film).pack(side="left", padx=5)
        
        # LANGKAH 2: Form Transaksi Pembelian
        f_trans = ctk.CTkFrame(left_panel)
        f_trans.pack(fill="x", pady=5)
        
        ctk.CTkLabel(f_trans, text="🎟️ Langkah 2: Input Transaksi Pembelian Tiket", font=("Arial", 13, "bold")).grid(row=0, column=0, columnspan=2, padx=15, pady=8, sticky="w")
        
        self.entries = {}
        labels = ["Nama Pelanggan:", "ID Jadwal Pilihan:", "Nomor Kursi (Seat):"]
        placeholders = ["Masukkan nama pembeli...", "Contoh: 1 atau 2", "Contoh: B12 B13 B14"]
        
        for idx, (lbl, ph) in enumerate(zip(labels, placeholders), start=1):
            ctk.CTkLabel(f_trans, text=lbl, font=("Arial", 12)).grid(row=idx, column=0, padx=15, pady=6, sticky="w")
            self.entries[lbl] = ctk.CTkEntry(f_trans, placeholder_text=ph, width=220)
            self.entries[lbl].grid(row=idx, column=1, padx=15, pady=6, sticky="w")
            
        ctk.CTkButton(f_trans, text="🔥 CETAK & BELI TIKET (INSERT)", fg_color="#e67e22", text_color="#ffffff", font=("Arial", 13, "bold"), command=self.beli_tiket).grid(row=4, column=0, columnspan=2, pady=15, padx=15, sticky="we")
        
        # Area Hasil Pencarian Vertikal Ke Bawah
        self.txt_struk = ctk.CTkTextbox(left_panel, height=210, font=("Courier", 12), fg_color="#1e1e1e")
        self.txt_struk.pack(fill="both", expand=True, pady=5)
        
        # Sisi Kanan (Monitor Kamus Jadwal Bioskop)
        right_panel = ctk.CTkFrame(main_container, width=380, fg_color="#1a233a")
        right_panel.pack(side="right", fill="both", padx=5)
        
        ctk.CTkLabel(right_panel, text="📋 MONITOR DATA JADWAL & ID", font=("Arial", 13, "bold"), text_color="#ffffff").pack(pady=10)
        self.txt_monitor = ctk.CTkTextbox(right_panel, width=340, fg_color="#0f172a", text_color="#d6b4fc", font=("Courier", 11))
        self.txt_monitor.pack(fill="both", expand=True, padx=15, pady=10)
        
        # PANEL BAWAH: Live Report Transaksi & Fitur Hapus
        bottom_panel = ctk.CTkFrame(self, height=150, fg_color="#000000")
        bottom_panel.pack(fill="x", side="bottom", padx=20, pady=15)
        
        f_btm_header = ctk.CTkFrame(bottom_panel, fg_color="transparent")
        f_btm_header.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(f_btm_header, text="📊 LIVE REPORT: TRANSAKSI TIKET (Tabel 4)", font=("Arial", 12, "bold"), text_color="#b388ff").pack(side="left")
        
        self.ent_hapus = ctk.CTkEntry(f_btm_header, placeholder_text="Masukkan No. Tiket...", width=160)
        self.ent_hapus.pack(side="right", padx=5)
        
        ctk.CTkButton(f_btm_header, text="🗑️ Hapus Tiket (DELETE)", fg_color="#e74c3c", font=("Arial", 11, "bold"), command=self.hapus_tiket).pack(side="right", padx=5)
        
        self.txt_live = ctk.CTkTextbox(bottom_panel, height=90, fg_color="#000000", text_color="#2ecc71", font=("Courier", 11))
        self.txt_live.pack(fill="both", expand=True, padx=10, pady=5)
        
        self.refresh_data()

    # ==========================================
    # CORE CRUD LOGIC / CONTROLLER FUNCTIONS
    # ==========================================
    def refresh_data(self):
        self.txt_monitor.delete("1.0", "end")
        self.txt_monitor.insert("end", f"{'ID':<4} {'JUDUL FILM':<22} {'STUDIO':<15}\n" + "-"*45 + "\n")
        
        with buat_koneksi() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT schedules.id, movies.title, studios.studio_name, schedules.show_time 
                FROM schedules 
                INNER JOIN movies ON schedules.movie_id = movies.id 
                INNER JOIN studios ON schedules.studio_id = studios.id
            """)
            for r in cursor.fetchall():
                self.txt_monitor.insert("end", f"[{r[0]}] {r[1][:18]:<20} {r[2]}\n    Jam: {r[3]}\n\n")
            
            self.txt_live.delete("1.0", "end")
            cursor.execute("""
                SELECT tickets.id, tickets.customer_name, movies.title, tickets.seat_number, schedules.price 
                FROM tickets 
                INNER JOIN schedules ON tickets.schedule_id = schedules.id 
                INNER JOIN movies ON schedules.movie_id = movies.id
            """)
            rows = cursor.fetchall()
            if not rows:
                self.txt_live.insert("end", " Database kosong. Belum ada tiket terjual.")
            for r in rows:
                self.txt_live.insert("end", f"🎟️ No.Tiket #{r[0]} | Pelanggan: {r[1]:<12} | Film: {r[2]:<20} | Seat: {r[3]:<10} | Harga: Rp {r[4]:,}\n")

    def cari_film(self):
        keyword = f"%{self.ent_cari.get()}%"
        with buat_koneksi() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT schedules.id, movies.title, movies.genre, studios.studio_name, schedules.show_time, schedules.price 
                FROM schedules 
                INNER JOIN movies ON schedules.movie_id = movies.id 
                INNER JOIN studios ON schedules.studio_id = studios.id 
                WHERE movies.title LIKE ? OR movies.genre LIKE ?
            """, (keyword, keyword))
            rows = cursor.fetchall()
            
        self.txt_struk.delete("1.0", "end")
        if not rows:
            self.txt_struk.insert("end", "❌ Film atau Genre tidak ditemukan.")
        for r in rows:
            self.txt_struk.insert("end", 
                f"🔑 ID JADWAL : {r[0]}\n"
                f"🎬 Judul Film : {r[1]} ({r[2]})\n"
                f"🏛️ Studio     : {r[3]}\n"
                f"🕒 Jam Tayang : {r[4]}\n"
                f"💰 Harga      : Rp {r[5]:,}\n"
                + "-"*45 + "\n"
            )

    def beli_tiket(self):
        nama = self.entries["Nama Pelanggan:"].get()
        sch_id = self.entries["ID Jadwal Pilihan:"].get()
        kursi_input = self.entries["Nomor Kursi (Seat):"].get()
        
        if not nama or not sch_id or not kursi_input:
            return messagebox.showwarning("Form Kosong", "Pastikan seluruh form pembelian sudah terisi!")
            
        daftar_kursi = [k.strip().upper() for k in kursi_input.replace(',', ' ').split() if k.strip()]
        
        with buat_koneksi() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT movies.title, studios.studio_name, schedules.show_time, schedules.price 
                FROM schedules 
                INNER JOIN movies ON schedules.movie_id = movies.id 
                INNER JOIN studios ON schedules.studio_id = studios.id 
                WHERE schedules.id = ?
            """, (sch_id,))
            detail = cursor.fetchone()
            
            if not detail:
                return messagebox.showerror("ID Salah", "ID Jadwal tidak terdaftar!")
                
            for kursi in daftar_kursi:
                cursor.execute("INSERT INTO tickets (schedule_id, seat_number, customer_name) VALUES (?, ?, ?)", (sch_id, kursi, nama))
            conn.commit()
            
        self.txt_struk.delete("1.0", "end")
        self.txt_struk.insert("end", f"🔥 TRANSAKSI BERHASIL ({len(daftar_kursi)} TIKET) 🔥\n" + "="*45 + "\n")
        self.txt_struk.insert("end", f"👤 Pelanggan  : {nama.upper()}\n")
        self.txt_struk.insert("end", f"🎬 Film       : {detail[0]}\n")
        self.txt_struk.insert("end", f"🏛️ Studio     : {detail[1]} | {detail[2]}\n")
        self.txt_struk.insert("end", f"💺 Kursi      : {', '.join(daftar_kursi)}\n")
        self.txt_struk.insert("end", f"💵 Satuan     : Rp {detail[3]:,}\n")
        self.txt_struk.insert("end", f"💰 TOTAL      : Rp {detail[3] * len(daftar_kursi):,}\n" + "="*45 + "\nSTATUS: LUNAS")
        
        for e in self.entries.values():
            e.delete(0, "end")
        self.refresh_data()

    def hapus_tiket(self):
        input_id = self.ent_hapus.get()
        ids = [int(x) for x in input_id.replace(',', ' ').split() if x.strip().isdigit()]
        
        if not ids or not messagebox.askyesno("Konfirmasi", f"Hapus tiket dengan ID {ids}?"):
            return
            
        with buat_koneksi() as conn:
            cursor = conn.cursor()
            cursor.execute(f"DELETE FROM tickets WHERE id IN ({','.join(['?']*len(ids))})", ids)
            cursor.execute("SELECT COUNT(*) FROM tickets")
            if cursor.fetchone()[0] == 0:
                cursor.execute("UPDATE sqlite_sequence SET seq = 0 WHERE name = 'tickets'")
            conn.commit()
            
        self.ent_hapus.delete(0, "end")
        self.refresh_data()

if __name__ == "__main__":
    inisialisasi_database_bioskop()
    BioskopSelvi().mainloop()