@echo off
chcp 65001 > nul
echo ================================================
echo         六爻排盘系统 - 打包脚本
echo ================================================
echo.

:: 设置工作目录为脚本所在目录
cd /d %~dp0

:: 清理之前的打包文件
echo [1/4] 清理旧的打包文件...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "__pycache__" rmdir /s /q "__pycache__"
echo 清理完成！
echo.

:: 检查图标文件是否存在
echo [2/4] 检查依赖文件...
if not exist "app.ico" (
    echo [警告] 未找到图标文件 app.ico
    echo 将使用默认图标继续打包...
) else (
    echo [成功] 找到图标文件 app.ico
)
echo.

:: 执行打包命令
echo [3/4] 开始打包...
echo ------------------------------------------------
pyinstaller --onefile ^
            --console ^
            --icon=app.ico ^
            --name=liuyao ^
            --clean ^
            --noconfirm ^
            liuyao.py
echo ------------------------------------------------
echo.

:: 检查打包结果
echo [4/4] 检查打包结果...
if exist "dist\liuyao.exe" (
    echo ================================================
    echo [成功] 打包完成！
    echo 输出文件：%cd%\dist\liuyao.exe
    echo ================================================
    
    :: 复制说明文档到dist目录
    if exist "README.md" (
        copy /y "README.md" "dist\" > nul
        echo [信息] 已复制 README.md 到输出目录
    )
) else (
    echo ================================================
    echo [失败] 打包失败，请检查错误信息！
    echo ================================================
)

echo.
pause
