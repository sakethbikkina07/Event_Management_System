#!/usr/bin/env pwsh
# EventPro Startup Script for Windows PowerShell

Write-Host "🚀 Starting EventPro Event Management System..." -ForegroundColor Cyan

# Activate virtual environment
Write-Host "📦 Activating Python virtual environment..." -ForegroundColor Yellow
& .\env\Scripts\Activate.ps1

# Install dependencies if needed
Write-Host "📚 Ensuring dependencies are installed..." -ForegroundColor Yellow
python -m pip install -q -r requirements.txt

# Start the Flask application
Write-Host ""
Write-Host "✅ Starting Flask development server..." -ForegroundColor Green
Write-Host "🌐 Access the application at: http://localhost:5000" -ForegroundColor Green
Write-Host "📝 Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

python app.py
