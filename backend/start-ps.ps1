# 知识库问答系统 - 启动脚本 (PowerShell)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  知识库问答系统 - 启动脚本" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$BackendDir = $PSScriptRoot

# 停止运行中的服务
Write-Host "[1/4] 停止运行中的服务..." -ForegroundColor Yellow
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 1

# 删除旧数据库
Write-Host ""
Write-Host "[2/4] 清理旧数据库..." -ForegroundColor Yellow
$ChromaDir = Join-Path $BackendDir "chroma_db"
if (Test-Path $ChromaDir) {
    Remove-Item -Path $ChromaDir -Recurse -Force
    Write-Host "  已删除 chroma_db 目录" -ForegroundColor Green
} else {
    Write-Host "  无旧数据库" -ForegroundColor Gray
}

# 安装依赖
Write-Host ""
Write-Host "[3/4] 安装依赖..." -ForegroundColor Yellow
Set-Location $BackendDir
pip install -r requirements.txt --quiet

# 运行测试
Write-Host ""
Write-Host "[4/4] 运行系统测试..." -ForegroundColor Yellow
python test_system.py

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  测试完成！" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "如果测试通过，启动服务：" -ForegroundColor White
Write-Host '  uvicorn app.main:app --reload --port 8000' -ForegroundColor Green
Write-Host ""
