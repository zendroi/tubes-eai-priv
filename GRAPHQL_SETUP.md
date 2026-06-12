# GraphQL Implementation Setup Guide

## 🎯 Quick Start

Anda sudah punya GraphQL schema dan resolvers. Sekarang tinggal install package dan jalankan.

## 📋 Step-by-Step Setup

### 1. Install Lighthouse GraphQL Package (Semua Service)

Di **setiap service folder** (user-service, food-service, order-service):

```bash
cd user-service
composer install

cd ../food-service
composer install

cd ../order-service
composer install
```

### 2. Publish Lighthouse Config (Optional)

Jika ingin customize Lighthouse config lebih lanjut:

```bash
php artisan vendor:publish --provider="Nuwave\Lighthouse\LighthouseServiceProvider"
```

### 3. Run Each Service

**Terminal 1 - User Service (Port 8001):**
```bash
cd user-service
php artisan migrate
php artisan db:seed
php artisan serve --port=8001
```

**Terminal 2 - Food Service (Port 8002):**
```bash
cd food-service
php artisan migrate
php artisan db:seed
php artisan serve --port=8002
```

**Terminal 3 - Order Service (Port 8003):**
```bash
cd order-service
php artisan migrate
php artisan db:seed
php artisan serve --port=8003
```

---

## 🔗 GraphQL Endpoints

Setelah service berjalan, GraphQL endpoint akan tersedia di:

| Service | Endpoint | URL |
|---------|----------|-----|
| User Service | GraphQL Playground | http://localhost:8001/graphql |
| Food Service | GraphQL Playground | http://localhost:8002/graphql |
| Order Service | GraphQL Playground | http://localhost:8003/graphql |

### Test Endpoint

Anda bisa langsung test di browser atau menggunakan tools seperti:
- **GraphQL Playground** (built-in, buka URL di atas)
- **Postman** (GraphQL support)
- **cURL** atau **Insomnia**

---

## 📝 Example Queries

### User Service

**Dapatkan semua users:**
```graphql
query {
  users(first: 10, page: 1) {
    data {
      id
      name
      email
    }
    total
    current_page
  }
}
```

**Dapatkan user spesifik:**
```graphql
query {
  user(id: 1) {
    id
    name
    email
  }
}
```

**Login user:**
```graphql
query {
  login(email: "refykarta@example.com", password: "password123") {
    user {
      id
      name
      email
    }
  }
}
```

**Create user (Mutation):**
```graphql
mutation {
  createUser(name: "Budi Santoso", email: "budi@example.com", password: "password123") {
    id
    name
    email
  }
}
```

---

### Food Service

**Dapatkan semua food:**
```graphql
query {
  foods(first: 10, page: 1) {
    data {
      id
      name
      price
      qty
      description
    }
    total
  }
}
```

**Cari food dengan low stock:**
```graphql
query {
  lowStockFoods(threshold: 10) {
    id
    name
    qty
    price
  }
}
```

**Create food (Mutation):**
```graphql
mutation {
  createFood(
    name: "Nasi Goreng",
    price: 15000,
    description: "Nasi goreng spesial",
    qty: 50
  ) {
    id
    name
    price
    qty
  }
}
```

---

### Order Service

**Dapatkan semua order:**
```graphql
query {
  orders(first: 10, page: 1) {
    data {
      id
      user_name
      food_name
      quantity
      total_price
      status
    }
    total
  }
}
```

**Create order (Mutation):**
```graphql
mutation {
  createOrder(user_id: 1, food_id: 1, quantity: 2) {
    success
    message
    order {
      id
      user_name
      food_name
      quantity
      total_price
      status
    }
    error
  }
}
```

**Get order stats:**
```graphql
query {
  orderStats {
    total_orders
    total_revenue
    average_order_value
    unique_users
    status_breakdown {
      status
      count
    }
  }
}
```

---

## ⚠️ Penting: Service-to-Service Communication

### Bagaimana Service Saling Berkomunikasi?

**Ketika Order Service membuat order:**
1. Order Service akan **HTTP call** ke User Service: `GET /api/users/{user_id}`
2. Order Service akan **HTTP call** ke Food Service: `GET /api/foods/{food_id}`
3. Jika kedua valid, order dibuat
4. Job diqueue untuk deduct stock secara asinkron (akan implement dengan RabbitMQ)

### URL Configuration

Service-to-service communication menggunakan URL yang di-define di `.env`:

**user-service/.env:**
```
USER_SERVICE_URL=http://localhost:8001
FOOD_SERVICE_URL=http://localhost:8002
ORDER_SERVICE_URL=http://localhost:8003
```

**food-service/.env:**
```
USER_SERVICE_URL=http://localhost:8001
FOOD_SERVICE_URL=http://localhost:8002
ORDER_SERVICE_URL=http://localhost:8003
```

**order-service/.env:**
```
USER_SERVICE_URL=http://localhost:8001
FOOD_SERVICE_URL=http://localhost:8002
ORDER_SERVICE_URL=http://localhost:8003
```

Di `config/services.php` sudah di-setup untuk read dari ENV:
```php
'user_service' => [
    'url' => env('USER_SERVICE_URL', 'http://localhost:8001'),
],
'food_service' => [
    'url' => env('FOOD_SERVICE_URL', 'http://localhost:8002'),
],
'order_service' => [
    'url' => env('ORDER_SERVICE_URL', 'http://localhost:8003'),
],
```

---

## 🚀 Untuk Development Antar Machine (3 Anggota)

Jika anggota menjalankan service di machine yang berbeda:

### Option 1: Gunakan IP Lokal (Recommended untuk testing)
1. Cari IP lokal Anda dengan `ipconfig` (Windows):
   ```
   IPv4 Address: 192.168.x.x
   ```

2. Update URL di `.env` anggota lain:
   ```
   USER_SERVICE_URL=http://192.168.1.100:8001  # IP Anggota 1
   FOOD_SERVICE_URL=http://192.168.1.101:8002  # IP Anggota 2
   ORDER_SERVICE_URL=http://192.168.1.102:8003 # IP Anggota 3
   ```

### Option 2: Gunakan Docker (Recommended untuk production)
- Semua service dalam container, auto-discover via network
- Akan implement next

---

## 🧪 Testing Connectivity

**Test apakah service bisa diakses:**

```bash
# Dari machine Anggota 3 (Order Service)
curl http://192.168.1.100:8001/api/health
curl http://192.168.1.101:8002/api/health
```

Jika response: `{"status":"ok","service":"user-service"}` → Berhasil! ✅

---

## 📚 Next Steps

Setelah GraphQL sudah berjalan:
1. ✅ GraphQL Backend Manual (DONE)
2. 📍 Setup Hasura (auto-generate GraphQL dari database)
3. 📍 Implement RabbitMQ (message broker untuk async)
4. 📍 Optimize Docker Compose
5. 📍 Testing & Documentation

---

## 🐛 Troubleshooting

**Error: "Class not found: App\GraphQL\Queries\UserQueries"**
- Pastikan file ada di path yang benar
- Run: `composer dumpautoload`

**GraphQL endpoint tidak respond**
- Pastikan Laravel cache di-clear: `php artisan cache:clear`
- Restart php artisan serve

**Service tidak bisa connect antar service**
- Check `.env` URL configuration
- Test dengan `curl` health endpoint
- Pastikan firewall tidak block port

