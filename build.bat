@echo off
chcp 65001 >nul

echo ========================================
echo   二十四节气・顺时养心
echo   PyInstaller 打包程序
echo ========================================

cd /d "%~dp0"


echo.
echo [1/6] 检查 Python 环境...

python --version

if errorlevel 1 (
    echo Python 未找到！
    pause
    exit
)


echo.
echo [2/6] 安装依赖...

python -m pip install -r requirements.txt

python -m pip install pyinstaller


echo.
echo [3/6] 清理旧文件...

if exist build (
    rmdir /s /q build
)

if exist dist (
    rmdir /s /q dist
)

if exist SolarTermsHeart.spec (
    del /q SolarTermsHeart.spec
)


echo.
echo [4/6] 生成背景音乐...

python scripts\generate_music.py


echo.
echo [5/6] 开始打包 EXE...

pyinstaller ^
 --noconfirm ^
 --clean ^
 --onefile ^
 --windowed ^
 --name "SolarTermsHeart" ^
 --add-data "assets;assets" ^
 --add-data "data;data" ^
 --hidden-import pygame ^
 --hidden-import pygame.font ^
 --hidden-import pygame.mixer ^
 main.py


echo.
echo [6/6] 打包完成！
echo.

echo 文件位置：

echo dist\SolarTermsHeart.exe

echo.

pause