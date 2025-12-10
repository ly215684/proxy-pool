@echo off

REM Proxy Pool 虚拟环境启动脚本
REM 此脚本将自动激活虚拟环境并运行项目

REM 设置工作目录为脚本所在目录
cd /d %~dp0

echo =========================================
echo         Proxy Pool 启动脚本          
echo =========================================
echo.
echo [1/3] 正在激活虚拟环境...
call .venv\Scripts\activate.bat

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] 虚拟环境激活失败！
    echo 请确保虚拟环境已正确创建在 .venv 目录中
    pause
    exit /b 1
)

echo [2/3] 虚拟环境激活成功！
echo 当前Python版本: 
python --version
echo.

echo [3/3] 正在启动Proxy Pool...
echo.
python start.py

REM 当程序结束时，保持窗口打开
echo.
echo =========================================
echo         Proxy Pool 已停止执行        
echo =========================================
pause