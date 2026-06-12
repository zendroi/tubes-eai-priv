# Ringkasan Tugas UTS IAE - GraphQL Implementation

## Update Terbaru - Docker, PostgreSQL, Hasura, RabbitMQ Berjalan

Status terakhir:
- Semua service Docker berjalan: User, Food, Order, 3 PostgreSQL DB, RabbitMQ, Hasura, Hasura metadata DB, dan Order Worker.
- Health endpoint berhasil: `8001/api/health`, `8002/api/health`, `8003/api/health`.
- RabbitMQ async order berhasil: `createOrder` membuat order `pending`, worker memproses queue `iae_orders`, status berubah menjadi `created`, dan stok food berkurang.
- Hasura sudah auto-track tiga tabel PostgreSQL: `public.users`, `public.foods`, dan `public.orders`.
- Metadata Hasura disimpan di `hasura/metadata.json` dan otomatis diaplikasikan oleh service `hasura-init`.
- Dokumentasi run terbaru ada di `HASURA_RABBITMQ_DOCKER.md`.

Command utama untuk tim:

```powershell
docker compose up -d --build
.\docker_seed_all.ps1
docker compose ps
```

Endpoint demo:

```text
User GraphQL   : http://localhost:8001/graphql
Food GraphQL   : http://localhost:8002/graphql
Order GraphQL  : http://localhost:8003/graphql
Hasura Console : http://localhost:8081/console
RabbitMQ UI    : http://localhost:15672
```

Credential:

```text
Hasura admin secret : iae_admin
RabbitMQ login      : iae / iae
```

## ✅ Yang Sudah Dikerjakan (Complete)

### 1. GraphQL Backend Manual Implementation

**User Service (Port 8001):**
- ✅ GraphQL schema dengan queries & mutations
- ✅ Resolver classes (UserQueries.php, UserMutations.php)
- ✅ Lighthouse configuration
- ✅ Health check endpoint

**Food Service (Port 8002):**
- ✅ GraphQL schema dengan queries & mutations
- ✅ Resolver classes (FoodQueries.php, FoodMutations.php)
- ✅ Lighthouse configuration
- ✅ Health check endpoint

**Order Service (Port 8003):**
- ✅ GraphQL schema dengan queries & mutations
- ✅ Resolver classes (OrderQueries.php, OrderMutations.php)
- ✅ Lighthouse configuration
- ✅ Health check endpoint

### 2. Service Integration
- ✅ Health check endpoints di semua service
- ✅ HTTP communication setup (sync)
- ✅ Service URL configuration (.env)
- ✅ Support multi-machine setup (IP-based)

### 3. Dokumentasi
- ✅ GRAPHQL_SETUP.md
- ✅ SERVICE_COMMUNICATION.md
- ✅ GRAPHQL_IMPLEMENTATION_SUMMARY.md

---

## 📁 Files yang Dibuat

```
user-service/
├─ graphql/schema.graphql (NEW)
├─ config/lighthouse.php (NEW)
├─ app/GraphQL/Queries/UserQueries.php (NEW)
├─ app/GraphQL/Mutations/UserMutations.php (NEW)
├─ composer.json (UPDATED - added nuwave/lighthouse)
└─ routes/api.php (UPDATED - added /health endpoint)

food-service/
├─ graphql/schema.graphql (NEW)
├─ config/lighthouse.php (NEW)
├─ app/GraphQL/Queries/FoodQueries.php (NEW)
├─ app/GraphQL/Mutations/FoodMutations.php (NEW)
├─ composer.json (UPDATED - added nuwave/lighthouse)
└─ routes/api.php (UPDATED - added /health endpoint)

order-service/
├─ graphql/schema.graphql (NEW)
├─ config/lighthouse.php (NEW)
├─ app/GraphQL/Queries/OrderQueries.php (NEW)
├─ app/GraphQL/Mutations/OrderMutations.php (NEW)
├─ composer.json (UPDATED - added nuwave/lighthouse)
└─ routes/api.php (UPDATED - added /health endpoint)
```

---

## 🚀 Yang Harus Dikerjakan Sekarang

### PHASE 1: Setup & Testing (Setiap Anggota - ~30 menit)

**Untuk Anggota 1 (User Service):**
```bash
cd user-service
composer install
php artisan migrate
php artisan db:seed
php artisan serve --port=8001
```
Then test: http://localhost:8001/graphql

**Untuk Anggota 2 (Food Service):**
```bash
cd food-service
composer install
php artisan migrate
php artisan db:seed
php artisan serve --port=8002
```
Then test: http://localhost:8002/graphql

**Untuk Anggota 3 (Order Service):**
```bash
cd order-service
composer install
php artisan migrate
php artisan db:seed
php artisan serve --port=8003
```
Then test: http://localhost:8003/graphql

### Verification Checklist
- [ ] All 3 services running
- [ ] Health endpoints work: `/api/health`
- [ ] GraphQL endpoints accessible: `/graphql`
- [ ] Test query berhasil di GraphQL Playground
- [ ] Service-to-service calls working

---

### PHASE 2: Hasura Setup (30 menit - 1 jam)

**Apa itu Hasura:**
- Auto-generate GraphQL dari database
- Admin UI untuk manage data
- Real-time capabilities
- Permission management

**Yang perlu dikerjakan:**
1. Setup Hasura Docker container
2. Connect ke 3 database (user_db, food_db, order_db)
3. Auto-generate GraphQL schema
4. Configure permissions

---

### PHASE 3: RabbitMQ Setup (1-2 jam)

**Apa itu RabbitMQ:**
- Message broker untuk async communication
- Order Service dispatch job ke queue
- Food Service process job di background
- Non-blocking communication

**Yang perlu dikerjakan:**
1. Setup RabbitMQ Docker container
2. Configure Laravel queue connection
3. Implement ProcessOrder job dengan RabbitMQ
4. Test async communication

---

### PHASE 4: Docker Optimization (1 jam)

**Yang perlu dikerjakan:**
1. Create Dockerfile untuk 3 services
2. Setup docker-compose.yml
3. Include Hasura & RabbitMQ
4. Test dengan `docker-compose up`

---

## 📝 Pembagian Kerja (Recommended)

### Anggota 1 - User Service Owner
- Setup & test User Service GraphQL
- Verify resolvers working
- Integration testing

### Anggota 2 - Food Service Owner
- Setup & test Food Service GraphQL
- Verify stock deduction logic
- Integration testing

### Anggota 3 - Order Service Owner (Orchestrator)
- Setup & test Order Service GraphQL
- Verify service-to-service calls
- Integration testing + dashboard

### Semua Anggota - Bersama-sama
- Hasura setup
- RabbitMQ setup
- Docker optimization
- Final testing & presentation

---

## ⏭️ Immediate Next Steps

**Di Terminal masing-masing:**

```bash
# Each member run this in their service folder
composer install
php artisan migrate
php artisan db:seed
php artisan serve --port=XXXX
```

**Test GraphQL:**
- Buka http://localhost:XXXX/graphql
- Coba query: `{ users(first: 5) { data { id name } } }`

**Verify service communication:**
```bash
curl http://localhost:8001/api/health
curl http://localhost:8002/api/health
curl http://localhost:8003/api/health
```

**Inform me when:**
- [ ] Semua service berjalan
- [ ] GraphQL endpoint accessible
- [ ] Service-to-service working

Then we proceed to **Hasura** phase.

---

## 📚 Dokumentasi untuk Referensi

**Baca file ini:**
1. `GRAPHQL_SETUP.md` - Setup guide & example queries
2. `SERVICE_COMMUNICATION.md` - Architecture & multi-machine setup
3. `GRAPHQL_IMPLEMENTATION_SUMMARY.md` - Complete overview

---

## 🎯 Timeline

```
TODAY:
├─ Anggota 1,2,3: Setup & test GraphQL (30 min)
└─ Verify semua service working

TOMORROW/NEXT SESSION:
├─ Hasura setup (1 hour)
├─ RabbitMQ setup (1-2 hours)
└─ Docker optimization (1 hour)

FINAL SESSION:
├─ E2E testing
├─ Documentation finalization
└─ Presentation prep
```

---

## ❓ Pertanyaan Penting

Sebelum lanjut, pastikan:

1. **Apakah semua anggota bisa menjalankan service mereka?**
2. **Apakah GraphQL endpoint accessible di browser?**
3. **Apakah service-to-service communication working?**

Jika ketiga point di atas sudah YES → kita bisa lanjut ke Hasura.

---

## 📞 Jika Ada Error

**Error: "Class not found"**
```bash
composer dumpautoload
```

**Error: "SQLSTATE[HY000]"**
```bash
php artisan migrate:fresh --seed
```

**GraphQL endpoint tidak respond**
```bash
php artisan cache:clear
php artisan config:clear
```

---

## 💾 Important Notes

1. **Jangan lupa `composer install`** setelah pull code
2. **Pastikan .env file ada** (copy dari .env.example jika perlu)
3. **Database harus terpisah** (user_db, food_db, order_db)
4. **Ports harus berbeda** (8001, 8002, 8003)
5. **Service URL configuration** harus benar di .env

---

## ✅ Success Criteria

Setelah Phase 1 complete:
- ✅ User Service GraphQL running
- ✅ Food Service GraphQL running
- ✅ Order Service GraphQL running
- ✅ Service-to-service communication working
- ✅ Health check endpoints responsive
- ✅ Database seeders populated with dummy data

Once all above ✅ → Ready for Hasura + RabbitMQ phases!

