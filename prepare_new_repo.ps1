# Script to prepare a clean repository for transfer to a new GitHub repo
# Run this after creating a new repository on GitHub

param(
    [Parameter(Mandatory=$true)]
    [string]$NewRepoUrl
)

Write-Host "Preparing clean repository for transfer to new GitHub repository..." -ForegroundColor Green

# Create a temporary directory
$tempDir = Join-Path $env:TEMP "physical-ai-book-clean-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
New-Item -ItemType Directory -Path $tempDir | Out-Null
Write-Host "Created temporary directory: $tempDir"

# Copy all files except .git directory and any .env files (for safety)
robocopy $PSScriptRoot $tempDir /E /XD .git /XF *.env

Write-Host "Files copied to temporary directory." -ForegroundColor Yellow
Write-Host "Now follow these steps:" -ForegroundColor Yellow
Write-Host "1. Open a new command prompt/PowerShell in the temporary directory: $tempDir"
Write-Host "2. Run: git init"
Write-Host "3. Run: git remote add origin $NewRepoUrl"
Write-Host "4. Run: git add ."
Write-Host "5. Run: git commit -m 'Initial commit'"
Write-Host "6. Run: git branch -M main"
Write-Host "7. Run: git push -u origin main"
Write-Host ""
Write-Host "After successful push, you can delete the temporary directory."