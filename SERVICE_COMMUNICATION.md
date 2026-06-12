# Service-to-Service Communication Architecture

## 🏗️ Arsitektur Komunikasi

```
┌─────────────────────────────────────────────────────────────┐
│                    CLIENT / FRONTEND                        │
└────────────┬──────────────────────────────┬─────────────────┘
             │                              │
             ▼                              ▼
    ┌─────────────────┐            ┌─────────────────┐
    │ Customer App    │            │ Admin Dashboard │
    │ (HTML/CSS/JS)   │            │ (REST/GraphQL)  │
    └────────┬────────┘            └────────┬────────┘
             │                              │
    ─────────┼──────────────────────────────┼─────────────────
    │        ▼                              ▼        │
    │   HTTP REST/GraphQL              HTTP REST    │
    │   Port 8001                      Port 8003    │
    │                                               │
    │        ┌─────────────────────────────────┐   │
    │        │     USER SERVICE                │   │
    │        │ (User Management, Auth)         │   │
    │        │ ┌──────────────────────────┐   │   │
    │        │ │ REST API  │ GraphQL      │   │   │
    │        │ │ /api/*    │ /graphql     │   │   │
    │        │ └──────────────────────────┘   │   │
    │        │ MySQL: user_service_db         │   │
    │        └──────────────┬──────────────────┘   │
    │                       │                      │
    │                       │ HTTP Call            │
    │                       │ GET /api/users/{id}  │
    │                       │                      │
    │                       ▼                      │
    │        ┌─────────────────────────────────┐   │
    │        │     ORDER SERVICE               │   │
    │        │ (Order Management, Orchestrator)│   │
    │        │ ┌──────────────────────────┐   │   │
    │        │ │ REST API  │ GraphQL      │   │   │
    │        │ │ /api/*    │ /graphql     │   │   │
    │        │ └──────────────────────────┘   │   │
    │        │ MySQL: order_service_db        │   │
    │        └──────────────┬────────┬────────┘   │
    │                       │        │            │
    │      HTTP Call        │        │ HTTP Call │
    │ GET /api/foods/{id}   │        │           │
    │                       │        └───────────┼─┐
    │                       ▼                    │ │
    │        ┌─────────────────────────────────┐│ │
    │        │     FOOD SERVICE                ││ │
    │        │ (Food Management, Stock)        ││ │
    │        │ ┌──────────────────────────┐   ││ │
    │        │ │ REST API  │ GraphQL      │   ││ │
    │        │ │ /api/*    │ /graphql     │   ││ │
    │        │ └──────────────────────────┘   ││ │
    │        │ MySQL: food_service_db         ││ │
    │        └─────────────────────────────────┘│ │
    │                                           │ │
    │          RabbitMQ Message Queue (Later)   │ │
    │                                           │ │
    └───────────────────────────────────────────┘ │
                                                  │
                                 Broadcast/notify │
                                 order processed  │
```

---

## 📡 Communication Patterns

### 1. **Synchronous Communication (HTTP) - Current**

**Flow: Create Order**

```
1. Client POST /api/orders
   {
     "user_id": 1,
     "food_id": 5,
     "quantity": 2
   }

2. Order Service → User Service (HTTP GET)
   GET /api/users/1
   Response: {
     "id": 1,
     "name": "Budi",
     "email": "budi@example.com"
   }

3. Order Service → Food Service (HTTP GET)
   GET /api/foods/5
   Response: {
     "id": 5,
     "name": "Nasi Goreng",
     "price": 15000,
     "qty": 50
   }

4. Validate:
   - User exists? ✅
   - Food exists? ✅
   - Stock sufficient (50 >= 2)? ✅

5. Create Order in Order Service DB
   {
     "id": 1,
     "user_id": 1,
     "user_name": "Budi",
     "food_id": 5,
     "food_name": "Nasi Goreng",
     "unit_price": 15000,
     "quantity": 2,
     "total_price": 30000,
     "status": "pending"
   }

6. Dispatch Job (ProcessOrder) - Async
   - Deduct stock di Food Service
   - Update order status
```

### 2. **Asynchronous Communication (RabbitMQ) - Will Implement**

```
Order Service → RabbitMQ Queue → Food Service

Keuntungan:
- Non-blocking (tidak menunggu response)
- Reliable (message di-queue jika service down)
- Scalable (multiple workers bisa process queue)
```

---

## 🔧 Implementation Details

### User Service (Port 8001)

**Endpoints:**
```
REST API:
- POST   /api/login
- GET    /api/users
- POST   /api/users
- GET    /api/users/{id}
- PUT    /api/users/{id}
- DELETE /api/users/{id}
- GET    /api/users/{id}/orders (call Order Service)
- GET    /api/health (health check)

GraphQL:
- POST /graphql (all queries & mutations)
```

**Database: user_service_db**
```
users table:
- id (PK)
- name
- email
- password (hashed)
- created_at
- updated_at
```

**Config (services.php):**
```php
'order_service' => ['url' => env('ORDER_SERVICE_URL')],
'food_service' => ['url' => env('FOOD_SERVICE_URL')],
```

---

### Food Service (Port 8002)

**Endpoints:**
```
REST API:
- GET    /api/foods
- POST   /api/foods
- GET    /api/foods/{id}
- PUT    /api/foods/{id}
- DELETE /api/foods/{id}
- GET    /api/health (health check)

GraphQL:
- POST /graphql (all queries & mutations)
```

**Database: food_service_db**
```
foods table:
- id (PK)
- name
- description
- price
- image
- qty (quantity/stock)
- created_at
- updated_at
```

**Called By:** Order Service

---

### Order Service (Port 8003) - Orchestrator

**Endpoints:**
```
REST API:
- GET    /api/orders (with filters: status, user_id)
- POST   /api/orders
- GET    /api/orders/{id}
- PUT    /api/orders/{id}
- DELETE /api/orders/{id}
- GET    /api/health (health check)

GraphQL:
- POST /graphql (all queries & mutations)

Web Dashboard:
- GET  / (dashboard page)
- POST /create-user (AJAX)
- POST /update-user (AJAX)
```

**Database: order_service_db**
```
orders table:
- id (PK)
- user_id (FK)
- user_name (denormalized from User Service)
- food_id (FK)
- food_name (denormalized from Food Service)
- unit_price (denormalized from Food Service)
- quantity
- total_price (calculated)
- status (pending, processing, completed, cancelled)
- created_at
- updated_at
```

**Called Services:**
- User Service: GET /api/users/{id}
- Food Service: GET /api/foods/{id}

---

## 🔗 Configuration Files

### .env (Semua Service)

```
APP_NAME="Service Name"
APP_ENV=local
APP_DEBUG=true
APP_URL=http://localhost:PORT

DB_CONNECTION=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_DATABASE=xxx_service_db
DB_USERNAME=root
DB_PASSWORD=

USER_SERVICE_URL=http://localhost:8001
FOOD_SERVICE_URL=http://localhost:8002
ORDER_SERVICE_URL=http://localhost:8003
```

### config/services.php

```php
<?php

return [
    'user_service' => [
        'url' => env('USER_SERVICE_URL', 'http://localhost:8001'),
    ],
    'food_service' => [
        'url' => env('FOOD_SERVICE_URL', 'http://localhost:8002'),
    ],
    'order_service' => [
        'url' => env('ORDER_SERVICE_URL', 'http://localhost:8003'),
    ],
];
```

---

## 📋 Multi-Machine Setup (3 Anggota)

Jika ketiga anggota menjalankan service di machine berbeda:

### Scenario:

```
Anggota 1 (User Service)
├─ Laptop IP: 192.168.1.100
├─ Port: 8001
└─ Database: user_service_db

Anggota 2 (Food Service)
├─ Laptop IP: 192.168.1.101
├─ Port: 8002
└─ Database: food_service_db

Anggota 3 (Order Service)
├─ Laptop IP: 192.168.1.102
├─ Port: 8003
└─ Database: order_service_db
```

### Configuration di Anggota 3 (Order Service):

**.env:**
```
USER_SERVICE_URL=http://192.168.1.100:8001
FOOD_SERVICE_URL=http://192.168.1.101:8002
ORDER_SERVICE_URL=http://localhost:8003
```

### Testing Connectivity

**Di Anggota 3, test apakah bisa connect ke Anggota 1 & 2:**

```bash
# Test Anggota 1
curl http://192.168.1.100:8001/api/health
# Response: {"status":"ok","service":"user-service"}

# Test Anggota 2
curl http://192.168.1.101:8002/api/health
# Response: {"status":"ok","service":"food-service"}
```

---

## 🚨 Common Issues & Solutions

### Issue 1: Service tidak bisa connect
```
Error: Connection refused
Solusi:
1. Pastikan service sudah running: php artisan serve
2. Cek firewall setting
3. Test dengan curl dari machine lain
4. Pastikan IP dan port benar
```

### Issue 2: CORS Error (jika client berbeda domain)
```
Error: CORS policy: No 'Access-Control-Allow-Origin'
Solusi:
1. Tambahkan middleware CORS di service
2. Atau gunakan package: fruitcake/laravel-cors
```

### Issue 3: Timeout ketika call service
```
Error: cURL error: Timeout
Solusi:
1. Increase timeout: Http::timeout(10)->get()
2. Cek network latency
3. Cek service yang di-call sedang down?
```

---

## ✅ Verification Checklist

Sebelum pindah ke RabbitMQ, pastikan:

- [ ] User Service berjalan di port 8001 dengan GraphQL `/graphql`
- [ ] Food Service berjalan di port 8002 dengan GraphQL `/graphql`
- [ ] Order Service berjalan di port 8003 dengan GraphQL `/graphql`
- [ ] Health check endpoint berjalan: `/api/health`
- [ ] Create order via GraphQL berhasil
- [ ] Service-to-service HTTP calls berfungsi
- [ ] Database setiap service terpisah
- [ ] Data tidak corrupt saat testing

