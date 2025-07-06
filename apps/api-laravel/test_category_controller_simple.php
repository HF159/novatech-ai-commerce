<?php

/**
 * Simplified Laravel AdminCategoryController Test Script
 * 
 * This script performs basic checks without requiring full Laravel bootstrap
 * to help identify the most common issues causing 500 errors.
 */

echo "=== Simplified AdminCategoryController Test Script ===\n";
echo "Checking basic file structure and syntax...\n\n";

// Test 1: Check if controller files exist
echo "1. Checking Controller Files...\n";
$adminControllerPath = __DIR__ . '/app/Http/Controllers/Admin/CategoryController.php';
$apiControllerPath = __DIR__ . '/app/Http/Controllers/Api/CategoryController.php';

if (file_exists($adminControllerPath)) {
    echo "✓ AdminCategoryController file exists\n";
    
    // Check file permissions
    if (is_readable($adminControllerPath)) {
        echo "✓ AdminCategoryController is readable\n";
    } else {
        echo "✗ AdminCategoryController is not readable\n";
    }
    
    // Check file size
    $fileSize = filesize($adminControllerPath);
    echo "  - File size: $fileSize bytes\n";
    
} else {
    echo "✗ AdminCategoryController file not found at: $adminControllerPath\n";
}

if (file_exists($apiControllerPath)) {
    echo "✓ API CategoryController file exists\n";
} else {
    echo "✗ API CategoryController file not found\n";
}

// Test 2: Check Model File
echo "\n2. Checking Model Files...\n";
$modelPath = __DIR__ . '/app/Models/Category.php';

if (file_exists($modelPath)) {
    echo "✓ Category model file exists\n";
    
    if (is_readable($modelPath)) {
        echo "✓ Category model is readable\n";
    } else {
        echo "✗ Category model is not readable\n";
    }
    
    $fileSize = filesize($modelPath);
    echo "  - File size: $fileSize bytes\n";
    
} else {
    echo "✗ Category model file not found at: $modelPath\n";
}

// Test 3: Check Migration Files
echo "\n3. Checking Migration Files...\n";
$migrationDir = __DIR__ . '/database/migrations';
$migrationFiles = glob($migrationDir . '/*categories*.php');

if (count($migrationFiles) > 0) {
    echo "✓ Found " . count($migrationFiles) . " category migration files:\n";
    foreach ($migrationFiles as $file) {
        echo "  - " . basename($file) . "\n";
    }
} else {
    echo "✗ No category migration files found\n";
}

// Test 4: Check Route File
echo "\n4. Checking Route Configuration...\n";
$routeFile = __DIR__ . '/routes/api.php';

if (file_exists($routeFile)) {
    echo "✓ API routes file exists\n";
    
    // Check if admin routes are defined
    $routeContent = file_get_contents($routeFile);
    if (strpos($routeContent, 'admin/categories') !== false) {
        echo "✓ Admin category routes found in api.php\n";
    } else {
        echo "✗ Admin category routes not found in api.php\n";
    }
    
    if (strpos($routeContent, 'AdminCategoryController') !== false) {
        echo "✓ AdminCategoryController referenced in routes\n";
    } else {
        echo "✗ AdminCategoryController not referenced in routes\n";
    }
    
} else {
    echo "✗ API routes file not found\n";
}

// Test 5: Check Configuration Files
echo "\n5. Checking Configuration Files...\n";
$configFiles = [
    'database' => __DIR__ . '/config/database.php',
    'app' => __DIR__ . '/config/app.php',
    'sanctum' => __DIR__ . '/config/sanctum.php'
];

foreach ($configFiles as $name => $path) {
    if (file_exists($path)) {
        echo "✓ $name.php config file exists\n";
    } else {
        echo "✗ $name.php config file not found\n";
    }
}

// Test 6: Check Environment File
echo "\n6. Checking Environment Configuration...\n";
$envFile = __DIR__ . '/.env';

if (file_exists($envFile)) {
    echo "✓ .env file exists\n";
    
    $envContent = file_get_contents($envFile);
    $requiredEnvVars = [
        'APP_KEY',
        'DB_CONNECTION',
        'DB_HOST',
        'DB_DATABASE',
        'DB_USERNAME'
    ];
    
    foreach ($requiredEnvVars as $var) {
        if (strpos($envContent, $var . '=') !== false) {
            echo "✓ $var is configured\n";
        } else {
            echo "✗ $var is missing from .env\n";
        }
    }
    
} else {
    echo "✗ .env file not found\n";
}

// Test 7: Check Vendor Dependencies
echo "\n7. Checking Vendor Dependencies...\n";
$vendorDir = __DIR__ . '/vendor';
$composerLock = __DIR__ . '/composer.lock';

if (is_dir($vendorDir)) {
    echo "✓ Vendor directory exists\n";
    
    // Check if autoload file exists
    if (file_exists($vendorDir . '/autoload.php')) {
        echo "✓ Composer autoload file exists\n";
    } else {
        echo "✗ Composer autoload file not found\n";
    }
    
} else {
    echo "✗ Vendor directory not found - run 'composer install'\n";
}

if (file_exists($composerLock)) {
    echo "✓ composer.lock file exists\n";
} else {
    echo "✗ composer.lock file not found\n";
}

// Test 8: Check Storage Permissions
echo "\n8. Checking Storage Permissions...\n";
$storageDir = __DIR__ . '/storage';
$storageSubdirs = ['logs', 'framework', 'app'];

if (is_dir($storageDir)) {
    echo "✓ Storage directory exists\n";
    
    if (is_writable($storageDir)) {
        echo "✓ Storage directory is writable\n";
    } else {
        echo "✗ Storage directory is not writable\n";
    }
    
    foreach ($storageSubdirs as $subdir) {
        $path = $storageDir . '/' . $subdir;
        if (is_dir($path)) {
            echo "✓ Storage/$subdir exists\n";
            if (is_writable($path)) {
                echo "✓ Storage/$subdir is writable\n";
            } else {
                echo "✗ Storage/$subdir is not writable\n";
            }
        } else {
            echo "✗ Storage/$subdir does not exist\n";
        }
    }
    
} else {
    echo "✗ Storage directory not found\n";
}

// Test 9: Check Log Files for Errors
echo "\n9. Checking Log Files...\n";
$logDir = __DIR__ . '/storage/logs';

if (is_dir($logDir)) {
    $logFiles = glob($logDir . '/*.log');
    
    if (count($logFiles) > 0) {
        echo "✓ Found " . count($logFiles) . " log files\n";
        
        // Check the latest log file for errors
        $latestLog = end($logFiles);
        if (file_exists($latestLog) && is_readable($latestLog)) {
            echo "  - Latest log: " . basename($latestLog) . "\n";
            
            // Read last few lines for recent errors
            $logContent = file_get_contents($latestLog);
            if (!empty($logContent)) {
                $lines = explode("\n", $logContent);
                $lastLines = array_slice($lines, -10);
                
                $errorFound = false;
                foreach ($lastLines as $line) {
                    if (strpos($line, 'ERROR') !== false || strpos($line, 'Exception') !== false) {
                        $errorFound = true;
                        break;
                    }
                }
                
                if ($errorFound) {
                    echo "  ⚠ Recent errors found in log file\n";
                    echo "  - Check the full log file for details\n";
                } else {
                    echo "  ✓ No recent errors in log file\n";
                }
            } else {
                echo "  - Log file is empty\n";
            }
        }
    } else {
        echo "  - No log files found\n";
    }
} else {
    echo "✗ Log directory not found\n";
}

// Test 10: Check Basic File Syntax (without executing PHP)
echo "\n10. Checking File Syntax...\n";
$criticalFiles = [
    'AdminCategoryController' => $adminControllerPath,
    'Category Model' => $modelPath,
    'API Routes' => $routeFile
];

foreach ($criticalFiles as $name => $path) {
    if (file_exists($path)) {
        $content = file_get_contents($path);
        
        // Basic syntax checks
        $openBraces = substr_count($content, '{');
        $closeBraces = substr_count($content, '}');
        $openParens = substr_count($content, '(');
        $closeParens = substr_count($content, ')');
        
        if ($openBraces === $closeBraces && $openParens === $closeParens) {
            echo "✓ $name: Basic syntax check passed\n";
        } else {
            echo "✗ $name: Potential syntax issues (mismatched braces/parentheses)\n";
            echo "  - Open braces: $openBraces, Close braces: $closeBraces\n";
            echo "  - Open parens: $openParens, Close parens: $closeParens\n";
        }
        
        // Check for basic PHP structure
        if (strpos($content, '<?php') === false) {
            echo "✗ $name: Missing PHP opening tag\n";
        } else {
            echo "✓ $name: PHP opening tag found\n";
        }
        
        // Check for namespace in classes
        if (strpos($path, 'Controller') !== false || strpos($path, 'Model') !== false) {
            if (strpos($content, 'namespace') === false) {
                echo "✗ $name: Missing namespace declaration\n";
            } else {
                echo "✓ $name: Namespace declaration found\n";
            }
        }
    }
}

echo "\n=== Summary ===\n";
echo "This test checked basic file structure and configuration.\n";
echo "If any critical issues were found above, they should be resolved first.\n\n";

echo "Common 500 Error Causes:\n";
echo "1. Missing or incorrect .env configuration\n";
echo "2. Database connection issues\n";
echo "3. Missing vendor dependencies (run 'composer install')\n";
echo "4. File permission issues (especially storage directory)\n";
echo "5. Syntax errors in controller or model files\n";
echo "6. Missing or incorrect route definitions\n";
echo "7. Middleware configuration issues\n\n";

echo "Next Steps:\n";
echo "1. Check the Laravel log files in storage/logs/ for specific error messages\n";
echo "2. Verify database connection and run migrations\n";
echo "3. Test the API endpoints with proper authentication\n";
echo "4. Check web server error logs\n\n";

echo "Test completed.\n";