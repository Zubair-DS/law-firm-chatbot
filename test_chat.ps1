#!/usr/bin/env powershell
# PowerShell test for GPT-4.1-mini chat endpoint

Write-Host "🧪 Testing GPT-4.1-mini Chat Endpoint" -ForegroundColor Cyan
Write-Host "=" * 50

$baseUrl = "http://localhost:8000"
$apiKey = "law-firm-api-key-2024"

# Test health endpoint first
try {
    Write-Host "🔍 Testing API health..." -ForegroundColor Yellow
    $healthResponse = Invoke-RestMethod -Uri "$baseUrl/api/v1/health" -Method Get -TimeoutSec 5
    Write-Host "✅ API is responding" -ForegroundColor Green
    Write-Host "Health Status: $($healthResponse | ConvertTo-Json -Depth 2)" -ForegroundColor Gray
} catch {
    Write-Host "❌ API health check failed: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# Test chat endpoint
$headers = @{
    "X-API-Key" = $apiKey
    "Content-Type" = "application/json"
}

$body = @{
    message = "Hello! Can you help me with a simple legal question?"
    conversation_id = "test-gpt41-mini-ps"
} | ConvertTo-Json

Write-Host ""
Write-Host "🔄 Sending chat request..." -ForegroundColor Yellow
Write-Host "📝 Message: Hello! Can you help me with a simple legal question?" -ForegroundColor Gray
Write-Host "⏳ Please wait..." -ForegroundColor Yellow

$startTime = Get-Date

try {
    $response = Invoke-RestMethod -Uri "$baseUrl/api/v1/chat" -Method Post -Headers $headers -Body $body -TimeoutSec 60
    
    $endTime = Get-Date
    $duration = ($endTime - $startTime).TotalSeconds
    
    Write-Host "⏱️  Response time: $($duration.ToString('F2'))s" -ForegroundColor Gray
    Write-Host "✅ SUCCESS: GPT-4.1-mini is working!" -ForegroundColor Green
    Write-Host ""
    Write-Host "📝 Response:" -ForegroundColor Cyan
    Write-Host "-" * 40 -ForegroundColor Gray
    Write-Host ($response | ConvertTo-Json -Depth 3) -ForegroundColor White
    Write-Host "-" * 40 -ForegroundColor Gray
    
} catch {
    Write-Host "❌ FAILED: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "🔍 Error Details: $($_.ErrorDetails.Message)" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=" * 50
Write-Host "📍 Configuration: gpt-4.1-mini with API version 2024-12-01-preview" -ForegroundColor Cyan
Write-Host "🌐 API Documentation: $baseUrl/docs" -ForegroundColor Cyan
