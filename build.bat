@echo off
chcp 65001 >nul
echo ========================================
echo  二十四节气・顺时养心 — 打包脚本
echo ========================================

cd /d "%~dp0"

echo.
echo [1/4] 安装依赖...
pip install -r requirements.txt
pip install pyinstaller

echo.
echo [2/4] 生成背景音乐...
python scripts\generate_music.py

echo.
echo [3/4] 打包 exe (单文件)...
pyinstaller --noconfirm ^
  --onefile ^
  --name "SolarTermsHeart" ^
  --windowed ^
  --add-data "data;data" ^
  --add-data "assets;assets" ^
  main.py

echo.
echo [4/4] 完成！
echo.
echo 可执行文件位置: dist\SolarTermsHeart.exe
echo.
pause
