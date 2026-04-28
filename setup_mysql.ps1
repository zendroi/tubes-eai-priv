$services = @("user-service", "food-service", "order-service")

foreach ($service in $services) {
    Write-Host "Reverting and migrating $service..."
    cd $service
    
    # Copy .env.example to .env to restore MySQL settings
    Copy-Item .env.example .env -Force
    
    # Generate app key again since we overwrote .env
    php artisan key:generate
    
    # Clear config cache
    php artisan config:clear
    
    # Run migrations
    php artisan migrate:fresh --force
    
    cd ..
}
Write-Host "MySQL migration completed successfully."
