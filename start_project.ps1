$root = Get-Location

Write-Host "Starting Backend..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root'; if (Test-Path .venv\Scripts\Activate.ps1) { .\.venv\Scripts\Activate.ps1 } else { Write-Warning 'Virtual environment not found at .venv' }; cd backend; python main.py"

Write-Host "Starting Frontend..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root'; cd frontend; npm run dev"

Write-Host "Services started."
