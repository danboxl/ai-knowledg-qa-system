@echo off
chcp 65001 >nul
echo ========================================
echo   知识库问答系统 - 一键启动
echo ========================================
echo.

cd /d "%~dp0"

REM 启动后端
echo [1/2] 启动后端服务...
start "后端服务" cmd /c "cd /d %~dp0backend && call start.bat"

REM 等待后端启动
timeout /t 3 /nobreak >nul

REM 启动前端
echo [2/2] 启动前端服务...
cd /d "%~dp0frontend"

REM 检查node_modules
if not exist "node_modules" (
    echo [信息] 安装前端依赖...
    call npm install
)

echo.
echo ========================================
echo   启动前端开发服务器...
echo ========================================
echo.
echo 前端地址: http://localhost:5173
echo.
echo 按任意键打开浏览器...
pause >nul

start http://localhost:5173

npm run dev

pause
