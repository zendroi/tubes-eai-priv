Write-Host "Migrating and seeding user-service..."
cd user-service
php artisan migrate:fresh --seed --force
cd ..

Write-Host "Migrating and seeding food-service..."
cd food-service
php artisan migrate:fresh --seed --force
cd ..

Write-Host "Migrating order-service..."
cd order-service
php artisan migrate:fresh --force
cd ..

Write-Host "Done!"
