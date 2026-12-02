import hashlib
import json
import os
import time


class Block:
    def __init__(self, index, timestamp, log_data, previous_hash, block_hash=None):
        self.index = index
        self.timestamp = timestamp
        self.log_data = log_data
        self.previous_hash = previous_hash
        self.hash = block_hash if block_hash else self.calculate_hash()

    def calculate_hash(self):
        """Menghasilkan hash SHA-256 berdasarkan atribut blok."""
        block_content = (
            str(self.index)
            + str(self.timestamp)
            + str(self.log_data)
            + str(self.previous_hash)
        )
        return hashlib.sha256(block_content.encode()).hexdigest()

    def to_dict(self):
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "log_data": self.log_data,
            "previous_hash": self.previous_hash,
            "hash": self.hash,
        }


class SecurityLogBlockchain:
    def __init__(self, storage_file="blockchain_logs.json"):
        self.storage_file = storage_file
        self.chain = []
        self.load_chain()

    def create_genesis_block(self):
        return Block(0, time.time(), "SYSTEM INIT: Security Log Blockchain Initialized", "0")

    def save_chain(self):
        """Menyimpan seluruh rantai blok ke file JSON."""
        with open(self.storage_file, "w") as f:
            json.dump([block.to_dict() for block in self.chain], f, indent=4)

    def load_chain(self):
        """Memuat rantai blok dari file JSON jika sudah ada."""
        if os.path.exists(self.storage_file):
            with open(self.storage_file, "r") as f:
                data = json.load(f)
                self.chain = [
                    Block(
                        item["index"],
                        item["timestamp"],
                        item["log_data"],
                        item["previous_hash"],
                        item["hash"],
                    )
                    for item in data
                ]
        else:
            self.chain = [self.create_genesis_block()]
            self.save_chain()

    def add_log_block(self, log_data):
        """Menambahkan log baru tanpa mengubah kode."""
        latest_block = self.chain[-1]
        new_block = Block(
            latest_block.index + 1,
            time.time(),
            log_data,
            latest_block.hash,
        )
        self.chain.append(new_block)
        self.save_chain()
        print(f"[+] Log berhasil dicatat ke Blok #{new_block.index} dan disimpan ke {self.storage_file}")

    def import_from_log_file(self, filepath):
        """Membaca setiap baris dari file .log eksternal dan memasukkannya ke blockchain."""
        if not os.path.exists(filepath):
            print(f"[!] File '{filepath}' tidak ditemukan.")
            return

        count = 0
        with open(filepath, "r") as f:
            for line in f:
                clean_line = line.strip()
                if clean_line:
                    self.add_log_block(clean_line)
                    count += 1
        print(f"[+] Selesai mengimpor {count} baris log dari {filepath}.")

    def validate_chain(self):
        """Memvalidasi integritas rantai dan mencatat metrik waktu."""
        start_time = time.perf_counter()
        verified_blocks = 1
        is_valid = True

        for i in range(1, len(self.chain)):
            curr = self.chain[i]
            prev = self.chain[i - 1]

            if curr.hash != curr.calculate_hash():
                print(f"\n[!] PERINGATAN: Manipulasi data terdeteksi pada Blok #{curr.index}!")
                is_valid = False
                break

            if curr.previous_hash != prev.hash:
                print(f"\n[!] PERINGATAN: Rantai terputus antara Blok #{prev.index} dan Blok #{curr.index}!")
                is_valid = False
                break

            verified_blocks += 1

        elapsed_ms = (time.perf_counter() - start_time) * 1000
        print("\n--- HASIL VALIDASI & METRIK ---")
        print(f"Status Validasi     : {'VALID (Aman)' if is_valid else 'TIDAK VALID (Dimanipulasi)'}")
        print(f"Blok Terverifikasi  : {verified_blocks} / {len(self.chain)} blok")
        print(f"Waktu Validasi      : {elapsed_ms:.4f} ms")

    def display_chain(self):
        print("\n" + "=" * 55)
        print(" RIWAYAT BLOK LOG KEAMANAN ")
        print("=" * 55)
        for b in self.chain:
            waktu = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(b.timestamp))
            print(f"Indeks        : {b.index}")
            print(f"Waktu         : {waktu}")
            print(f"Data Log      : {b.log_data}")
            print(f"Previous Hash : {b.previous_hash}")
            print(f"Current Hash  : {b.hash}")
            print("-" * 55)


# ==========================================
# MENU INTERAKTIF TERMINAL
# ==========================================
if __name__ == "__main__":
    bc = SecurityLogBlockchain()

    while True:
        print("\n=== SISTEM INTEGRITAS LOG BLOCKCHAIN (LINUX) ===")
        print("1. Tambah Log Baru (Input Manual)")
        print("2. Impor Log dari File Teks (.log)")
        print("3. Lihat Semua Blok Log")
        print("4. Validasi Integritas Blockchain")
        print("5. Reset / Hapus Database Blockchain")
        print("0. Keluar")

        pilihan = input("Pilih menu [0-5]: ").strip()

        if pilihan == "1":
            isi_log = input("Masukkan teks log keamanan: ").strip()
            if isi_log:
                bc.add_log_block(isi_log)
        elif pilihan == "2":
            nama_file = input("Masukkan nama file log (misal: auth_sample.log): ").strip()
            bc.import_from_log_file(nama_file)
        elif pilihan == "3":
            bc.display_chain()
        elif pilihan == "4":
            # Muat ulang dari file JSON untuk memastikan perubahan eksternal terbaca
            bc.load_chain()
            bc.validate_chain()
        elif pilihan == "5":
            if os.path.exists(bc.storage_file):
                os.remove(bc.storage_file)
            bc = SecurityLogBlockchain()
            print("[*] Blockchain berhasil di-reset ke Genesis Block.")
        elif pilihan == "0":
            print("Keluar dari program.")
            break
        else:
            print("[!] Pilihan tidak valid.")
