"""Simulasi beban RevoShop: 50 pengguna naik bertahap sampai 200 pengguna.

Hanya membaca data (GET) supaya database tidak berubah.
Jalankan dari folder utama proyek (server harus sudah menyala di port 5001):

    locust -f loadtest/locustfile.py --headless --host http://127.0.0.1:5001 \
        --csv loadtest/hasil
"""
import random

from locust import HttpUser, LoadTestShape, between, events, task

PUNCAK = {"pengguna": 0, "detik": 0}


class Pembeli(HttpUser):
    """Satu 'pembeli' virtual yang suka lihat-lihat toko."""

    wait_time = between(0.5, 2)

    @task(5)
    def lihat_semua_produk(self):
        self.client.get("/products", name="GET /products")

    @task(3)
    def lihat_satu_produk(self):
        product_id = random.randint(1, 15)
        self.client.get(f"/products/{product_id}", name="GET /products/<id>")

    @task(2)
    def lihat_semua_kategori(self):
        self.client.get("/categories", name="GET /categories")

    @task(1)
    def lihat_satu_kategori(self):
        category_id = random.randint(1, 6)
        self.client.get(f"/categories/{category_id}", name="GET /categories/<id>")


class NaikBertahap(LoadTestShape):
    """Atur jumlah pengguna: 50 dulu, naik ke 200, tahan sebentar, lalu selesai."""

    # (sampai detik ke-, jumlah pengguna, kecepatan tambah per detik)
    stages = [
        (30, 50, 10),    # 0-30 detik: 50 pengguna
        (90, 200, 5),    # 30-90 detik: naik ke 200 pengguna
        (120, 200, 5),   # 90-120 detik: tahan di 200 pengguna
    ]

    def tick(self):
        waktu = self.get_run_time()
        PUNCAK["detik"] = int(waktu)
        for batas, pengguna, kecepatan in self.stages:
            if waktu < batas:
                PUNCAK["pengguna"] = max(PUNCAK["pengguna"], pengguna)
                return pengguna, kecepatan
        return None


@events.quitting.add_listener
def cetak_ringkasan(environment, **kwargs):
    print()
    print("=== RINGKASAN SIMULASI ===")
    print(f"Pengguna puncak : {PUNCAK['pengguna']}")
    print(f"Lama simulasi   : {PUNCAK['detik']} detik")
    gagal = environment.stats.total.num_failures
    print(f"Jumlah gagal    : {gagal}")
