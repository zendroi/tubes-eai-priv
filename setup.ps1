$services = @("user-service", "food-service", "order-service")

foreach ($service in $services) {
    Write-Host "Setting up $service..."
    cd $service
    
    # Run composer install
    composer install --no-interaction
    
    # Copy .env.example to .env
    Copy-Item .env.example .env
    
    # Create database.sqlite
    $dbPath = "database\database.sqlite"
    New-Item -Path $dbPath -ItemType File -Force
    
    # Update .env for SQLite
    $envContent = Get-Content .env
    $envContent = $envContent -replace '^DB_CONNECTION=mysql', 'DB_CONNECTION=sqlite'
    $envContent = $envContent -replace '^DB_HOST=.*', '# DB_HOST='
    $envContent = $envContent -replace '^DB_PORT=.*', '# DB_PORT='
    $envContent = $envContent -replace '^DB_DATABASE=.*', '# DB_DATABASE='
    $envContent = $envContent -replace '^DB_USERNAME=.*', '# DB_USERNAME='
    $envContent = $envContent -replace '^DB_PASSWORD=.*', '# DB_PASSWORD='
    Set-Content .env $envContent
    
    # Generate app key
    php artisan key:generate
    
    # Run migrations
    php artisan migrate --force
    
    cd ..
}
Write-Host "Setup completed successfully."
