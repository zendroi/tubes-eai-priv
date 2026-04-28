# Tugas UTS Integrasi Aplikasi Enterprise (IAE) - Microservices Food Order

Proyek ini adalah implementasi arsitektur Microservices menggunakan Laravel 11 untuk sistem pemesanan makanan, yang terdiri dari tiga layanan mandiri dan satu aplikasi *frontend* (*Customer Web App*).

## Arsitektur Layanan

1. **User Service (Port 8001)**: Mengelola otentikasi (login/register) dan data pengguna.
2. **Food Service (Port 8002)**: Mengelola katalog menu makanan, stok (*quantity*), dan harga.
3. **Order Service (Port 8003)**: Mengelola transaksi pesanan, terintegrasi dengan User dan Food Service, serta menyediakan antarmuka Dashboard Admin Terpusat (Opsboard).
4. **Customer Web App (Frontend)**: Aplikasi web interaktif untuk pelanggan menggunakan Vanilla JS, HTML, dan CSS dengan desain modern *Gradient Dark Noise*.

## Persyaratan Sistem
- PHP 8.2+
- Composer
- MySQL (melalui XAMPP/MAMP/sejenisnya)
- Node.js (opsional, tidak wajib)

## Cara Menjalankan Proyek

### 1. Menyiapkan Database
Pastikan modul **Apache** dan **MySQL** di XAMPP Anda sudah berjalan. Proyek ini membutuhkan tiga *database* yang akan dibuat secara otomatis:
- `user_service_db`
- `food_service_db`
- `order_service_db`

Jalankan *script* persiapan *database* yang sudah kami sediakan di dalam folder utama:
```bash
# Melalui PowerShell
.\seed_all.ps1
```
*Script ini akan melakukan reset penuh (`migrate:fresh`) dan mengisi data dummy (`--seed`) ke ketiga layanan.*

### 2. Menjalankan Microservices
Anda harus menyalakan ketiga server secara bersamaan di terminal yang berbeda. Buka 3 terminal baru:

**Terminal 1 (User Service):**
```bash
cd user-service
php artisan serve --port=8001
```

**Terminal 2 (Food Service):**
```bash
cd food-service
php artisan serve --port=8002
```

**Terminal 3 (Order Service):**
```bash
cd order-service
php artisan serve --port=8003
```

### 3. Mengakses Aplikasi

**A. Customer Web App (Pelanggan)**
Buka *File Explorer*, arahkan ke folder `customer-app`, lalu klik dua kali pada file `index.html`.
Atau jika menggunakan VS Code Live Server, jalankan *Live Server* pada file `index.html`.
- **Fitur:** Register, Login, Lihat Menu, Order Makanan, Lihat Riwayat.
- **Akun Dummy (Seeder):** 
  - Email: `refykarta@example.com`
  - Password: `password123`

**B. Dashboard Admin (Opsboard)**
Buka *browser* Anda dan kunjungi: `http://127.0.0.1:8003`
- **Fitur:** Manajemen pengguna, manajemen makanan (tambah/edit stok & gambar), manajemen order, pemantauan status layanan secara *real-time*.

## Catatan Kebersihan Basis Data
Tabel-tabel bawaan (*default*) dari Laravel seperti `jobs`, `failed_jobs`, `job_batches`, `cache`, dan `sessions` sengaja dihapus agar *database* menjadi sangat ringan dan bersih karena tidak digunakan di tingkat arsitektur *stateless API* ini.
