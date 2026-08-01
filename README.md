# 《二十四节气・顺时养心——跟着四季调节身心情绪》

互动数字艺术绘本 · Python + Pygame · 海淀区科创线上赛作品

## 作品简介

这是一本会动的中国国风绘本。打开程序，第一视觉是一幅四季山水长卷——不是菜单，不是 PPT。六个节气隐藏在自然画面之中，轻触即可进入动态国画绘本页，在动画与古卷文字间感受「顺时养心」。

## 快速运行

```bash
pip install -r requirements.txt
python scripts/generate_music.py
python main.py
```

## 操作说明

| 操作 | 功能 |
|------|------|
| 鼠标点击 | 进入节气 / 返回 / 跳过开场 |
| 鼠标拖拽 | 在长卷上左右浏览 |
| F11 | 全屏 / 退出全屏 |
| M | 静音 / 恢复音乐 |
| ESC | 从节气页返回长卷 |
| 窗口缩放 / 最大化 | 自动适配，点击位置同步映射 |

## 项目结构

```
painter/
├── main.py                 # 程序入口
├── requirements.txt
├── build.bat               # 一键打包
├── data/
│   └── terms.json          # 六个节气内容
├── assets/
│   ├── fonts/              # 可选：放置中文字体
│   └── music/              # 运行 generate_music.py 后生成
├── modules/
│   ├── scaling.py          # 窗口自适应
│   ├── scene.py            # 场景管理
│   ├── animation.py        # 粒子/转场/缓动
│   ├── text.py             # 卷轴文字
│   ├── sound.py            # 背景音乐
│   ├── painter.py          # 程序化国风绘画
│   ├── intro_scene.py      # 开场动画
│   ├── home_scene.py       # 四季长卷首页
│   ├── term_scene.py       # 节气绘本页
│   └── ending_scene.py     # 结束语
├── scripts/
│   └── generate_music.py   # 生成五声音阶 ambient 音乐
└── docs/
    └── DEVELOPMENT_PLAN.md
```

## 打包为 exe

### 方法一：一键打包

双击 `build.bat`，或在命令行执行：

```bash
build.bat
```

### 方法二：手动打包

```bash
pip install pyinstaller
python scripts/generate_music.py
pyinstaller --noconfirm --onefile --name "SolarTermsHeart" --windowed --add-data "data;data" --add-data "assets;assets" main.py
```

打包完成后，可执行文件位于：

```
dist/SolarTermsHeart.exe
```

### exe 使用说明

1. 将 `dist/SolarTermsHeart.exe` 复制到任意 Windows 电脑即可运行，无需安装 Python。
2. 首次启动约需 3–5 秒（单文件解压）。
3. 程序自带中文字体回退（Windows 系统字体）和背景音乐。
4. 支持窗口拖拽缩放、最大化、F11 全屏。
5. 右上角保留 Windows 标准关闭按钮。

## 六个节气入口（长卷中）

| 节气 | 位置提示 | 动画 |
|------|----------|------|
| 立春 | 春段破土小草 | 草木生长 |
| 春分 | 春段日月 | 日月平衡旋转 |
| 立夏 | 夏段树木 | 树叶摇动、光影 |
| 小暑 | 夏段荷花花瓣 | 花瓣飘落 |
| 立秋 | 秋段树林 | 秋叶下降 |
| 冬至 | 冬段月光 | 雪花飘落 |

浏览完全部六个节气后，右上角出现「终」字印章，点击进入结束语。

## 自定义

- **字体**：将 `.ttf` / `.otf` 放入 `assets/fonts/`，程序优先加载。
- **音乐**：替换 `assets/music/` 下同名 WAV 文件即可。
- **内容**：编辑 `data/terms.json` 修改节气文字。

## 技术说明

- 设计分辨率 1920×1080，等比 letterbox 缩放
- 绘画层 80% + 卷轴文字 20%
- 程序化国风绑图，无外部图片依赖
- 面向对象场景架构，JSON 驱动内容
