# 《二十四节气・顺时养心》开发方案

## 一、项目定位

**类型**：互动数字艺术绘本（非游戏 / 非 PPT）  
**核心**：国风绘画 + 轻交互 + 顺时养心主题  
**目标平台**：Windows 可执行程序 (.exe)

## 二、目录结构

```
painter/
├── main.py                 # 入口：窗口、事件循环、场景切换
├── requirements.txt
├── build.bat               # PyInstaller 打包脚本
├── README.md
├── docs/
│   └── DEVELOPMENT_PLAN.md
├── data/
│   └── terms.json          # 六个节气内容
├── assets/
│   ├── fonts/              # 中文字体（打包时复制或使用系统字体）
│   ├── music/              # 背景音乐 WAV/OGG
│   └── images/             # 可选静态素材
└── modules/
    ├── __init__.py
    ├── scaling.py          # 窗口自适应与坐标映射
    ├── scene.py            # 场景基类与管理器
    ├── animation.py        # 粒子、转场、缓动动画
    ├── text.py             # 卷轴文字、逐字显示
    ├── sound.py            # 背景音乐管理
    ├── painter.py          # 程序化国风绘画层
    ├── intro_scene.py      # 开场四季动画
    ├── home_scene.py       # 首页四季长卷
    ├── term_scene.py       # 节气绘本页
    └── ending_scene.py     # 结束语
```

## 三、类设计

### 3.1 ScalingManager (`scaling.py`)

| 职责 | 说明 |
|------|------|
| 设计分辨率 | 1920×1080 逻辑坐标 |
| 缩放模式 | 等比 letterbox，保持画面比例 |
| 坐标映射 | `screen_to_logical()` / `logical_to_screen()` |
| 全屏 | F11 切换，`RESIZABLE` + 最大化支持 |

### 3.2 Scene 体系 (`scene.py`)

```
Scene (ABC)
├── update(dt)
├── draw(surface)
├── handle_event(event) -> Optional[str]   # 返回场景切换指令
└── on_enter() / on_exit()

SceneManager
├── register(name, scene)
├── switch(name, **kwargs)
└── current
```

**场景流转**：

```
intro → home → term_{id} → home
              ↓ (全部浏览后)
            ending → home
```

### 3.3 AnimationSystem (`animation.py`)

- `Particle` / `ParticleSystem`：花瓣、雪花、落叶
- `Easing`：缓动函数
- `InkTransition`：水墨转场遮罩
- `GrowthAnimation`：草木生长
- `CelestialAnimation`：日月旋转

### 3.4 TextRenderer (`text.py`)

- 底部 20% 卷轴区域
- 半透明宣纸纹理背景
- 逐字淡入（typewriter + alpha）
- 竖排/横排古风排版

### 3.5 SoundManager (`sound.py`)

- 按季节切换 BGM
- 循环播放、音量渐变
- 资源缺失时静默降级

### 3.6 Painter (`painter.py`)

程序化绘制国风元素（无外部图片依赖）：

- 远山层叠、水墨渐变
- 树木、花草、太阳、月亮
- 水波、云雾
- 节气印章热点

## 四、交互设计

### 首页（四季长卷）

- 横向卷轴，自动缓慢平移 + 鼠标拖拽
- 六个隐藏热点（植物/花/日/月/印章）对应节气
- 悬停时微光提示，点击水墨转场进入

### 节气页

- 80% 绘画区 + 20% 文字卷轴
- 每节气独立动画主题
- 返回：点击左上角「返」或 ESC

## 五、技术要点

1. **中文**：优先 `assets/fonts/`，回退 Windows 系统字体
2. **稳定性**：资源 try/except，主循环统一 delta time
3. **打包**：PyInstaller `--onefile` + `--add-data` 包含 data/assets

## 六、开发阶段（本次交付）

- [x] 第一步：结构与方案
- [x] 第二步：窗口 + 缩放 + 场景
- [x] 第三步：绘画 / 动画 / 文字 / 音乐
- [x] 第四步：terms.json + 六节气
- [x] 第五步：视觉与转场优化
- [x] 第六步：打包说明与 build.bat
