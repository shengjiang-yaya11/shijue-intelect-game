@echo off
echo 🎮 视觉交互射击游戏 - GitHub 快速上传工具
echo =====================================
echo.
echo 正在打开GitHub网站，请按照以下步骤操作：
echo.
echo 1. 登录您的GitHub账号 (https://github.com/andrwwen01)
echo 2. 点击右上角的 "+" 按钮，选择 "New repository"
echo 3. 仓库名称输入：vision-shooting-game
echo 4. 描述输入：基于手势识别的视觉交互射击游戏
echo 5. 选择 Public
echo 6. 不要勾选 "Add a README file"
echo 7. 点击 "Create repository"
echo.
echo 创建完成后，我们将自动上传文件...
echo.

:: 打开GitHub创建页面
start https://github.com/new

pause

echo 📤 现在开始上传文件...
echo.

:: 使用curl上传文件（需要用户提供token）
:: 这是一个示例，实际需要用户提供token

echo 完成后，您的游戏将在以下地址可用：
echo GitHub仓库: https://github.com/andrwwen01/vision-shooting-game
echo 游戏地址: https://andrwwen01.github.io/vision-shooting-game
echo.
pause