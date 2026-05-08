# GitHub 上传指南

## 📋 上传到GitHub的步骤

### 方法1: 通过GitHub网页界面（推荐）

1. **登录GitHub**
   - 访问 [GitHub.com](https://github.com/andrwwen01)
   - 使用您的账号登录

2. **创建新仓库**
   - 点击右上角的 "+" 按钮
   - 选择 "New repository"
   - 仓库名称：`vision-shooting-game`
   - 描述：`基于手势识别的视觉交互射击游戏`
   - 选择 Public
   - 不要勾选 "Add a README file"（我们已有）

3. **上传文件**
   - 点击 "uploading an existing file"
   - 将以下文件拖拽到上传区域：
     - `index.html`
     - `game.js`
     - `README.md`
   - 点击 "Commit changes"

### 方法2: 使用Git命令行

1. **在GitHub创建空仓库**
   - 仓库名：`vision-shooting-game`
   - 选择 Public
   - 不要初始化README

2. **推送代码**
```bash
cd "E:\shijue-intelact"
git remote set-url origin https://github.com/andrwwen01/vision-shooting-game.git
git push -u origin master
```

### 方法3: 使用GitHub Desktop

1. **安装GitHub Desktop**
2. **添加本地仓库**
   - File > Add Local Repository
   - 选择 `E:\shijue-intelact` 文件夹
3. **发布到GitHub**
   - 点击 "Publish repository"
   - 仓库名：`vision-shooting-game`
   - 选择 Public
   - 点击 "Publish repository"

## 🎮 启用GitHub Pages

上传完成后，启用在线游戏：

1. 进入仓库设置
2. 滚动到 "Pages" 部分
3. Source 选择 "Deploy from a branch"
4. Branch 选择 "master"
5. Folder 选择 "/ (root)"
6. 点击 "Save"

## 🌐 访问地址

上传成功后，游戏将在以下地址可用：
- 仓库地址：`https://github.com/andrwwen01/vision-shooting-game`
- 游戏地址：`https://andrwwen01.github.io/vision-shooting-game`

## 📤 文件清单

要上传的文件：
- ✅ `index.html` (5.2KB) - 游戏主页面
- ✅ `game.js` (13.6KB) - 游戏核心逻辑
- ✅ `README.md` (4.2KB) - 项目说明

---
**提示：选择任意一种方法完成上传即可！**