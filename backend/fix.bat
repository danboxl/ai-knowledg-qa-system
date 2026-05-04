@echo off
chcp 65001 >nul
echo ========================================
echo   知识库问答系统 - 修复脚本
echo ========================================
echo.

cd /d "%~dp0"

echo [1/4] 停止运行中的服务...
taskkill /f /im python.exe 2>nul
taskkill /f /im uvicorn.exe 2>nul
timeout /t 2 /nobreak >nul

echo.
echo [2/4] 删除旧数据库（解决兼容性问题）...
if exist "chroma_db" (
    rd /s /q "chroma_db"
    echo   已删除 chroma_db 目录
) else (
    echo   无旧数据库
)

if exist "test_chroma" (
    rd /s /q "test_chroma"
    echo   已删除 test_chroma 目录
) else (
    echo   无测试数据库
)

echo.
echo [3/4] 重新安装依赖...
if not exist "venv\Scripts\activate.bat" (
    echo   创建虚拟环境...
    python -m venv venv
)

call venv\Scripts\activate.bat

REM 升级pip
python -m pip install --upgrade pip -q

REM 安装依赖
pip install -r requirements.txt -q

echo.
echo [4/4] 运行测试...
python test_system.py

echo.
echo ========================================
echo   修复完成！
echo ========================================
echo.
echo 如果所有测试通过，可以启动服务：
echo   uvicorn app.main:app --reload --port 8000
echo.
pause
