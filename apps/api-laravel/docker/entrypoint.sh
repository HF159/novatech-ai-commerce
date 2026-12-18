#!/bin/sh
set -e
# Generate an app key once, run migrations, then serve the API.
grep -q '^APP_KEY=base64' .env || php artisan key:generate --force
php artisan migrate --force
php artisan storage:link 2>/dev/null || true
exec php artisan serve --host=0.0.0.0 --port=8000
