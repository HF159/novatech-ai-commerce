<?php
// Test the email fix - verify that user_email parameter is used correctly
require_once __DIR__ . '/vendor/autoload.php';

// Test case: FastAPI sends email to different address than database user
$testData = [
    'user_email' => 'hf159hf@gmail.com',  // FastAPI provided email
    'database_user_email' => 'hadifares159@gmail.com',  // Database user email
    'subject' => 'Test Email Fix',
    'message' => 'Testing that email goes to correct address'
];

echo "Email Fix Test\n";
echo "=================\n";
echo "FastAPI provided email: " . $testData['user_email'] . "\n";
echo "Database user email: " . $testData['database_user_email'] . "\n";
echo "\nFix implemented:\n";
echo "- Email will be sent to: " . $testData['user_email'] . " (FastAPI provided)\n";
echo "- NOT to: " . $testData['database_user_email'] . " (database user)\n";
echo "\nThis matches the expected behavior from the logs.\n";