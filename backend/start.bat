@echo off
chcp 65001 >nul
echo ========================================
echo   知识库问答系统 - 后端启动脚本
echo ========================================
echo.

cd /d "%~dp0"

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python 3.10+
    pause
    exit /b 1
)

REM 检查虚拟环境
if not exist "venv\Scripts\activate.bat" (
    echo [信息] 创建虚拟环境...
    python -m venv venv
)

REM 激活虚拟环境
echo [信息] 激活虚拟环境...
call venv\Scripts\activate.bat

REM 检查依赖
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo [信息] 安装依赖包...
    pip install -r requirements.txt
)

REM 检查.env
if not exist ".env" (
    echo [警告] 未找到.env文件，将使用默认配置
)

REM 启动服务
echo.
echo ========================================
echo   启动FastAPI服务...
echo ========================================
echo.
echo 后端地址: http://localhost:8000
echo API文档:  http://localhost:8000/docs
echo.
echo 按 Ctrl+C 停止服务
echo.

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

pause
