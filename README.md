# PNG/JPG 转 SVG 工具

一个将 PNG/JPG 图像转换为 SVG 矢量图形的 Python 工具。

## 功能特点

- 使用图像分割算法识别颜色区域
- 将相似颜色的像素组合成矢量路径
- 支持透明度通道
- 可调节的参数以优化转换质量

## 安装

1. 确保已安装 [uv](https://github.com/astral-sh/uv)
2. 创建虚拟环境并安装依赖：

```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

## 使用方法

### 基本用法

```bash
python png_to_svg.py input.png output.svg
python png_to_svg.py input.jpg output.svg
```

### 高级选项

```bash
python png_to_svg.py input.png output.svg --scale 2.0 --tolerance 15 --min-size 20
python png_to_svg.py input.jpg output.svg --scale 2.0 --tolerance 15 --min-size 20
```

参数说明：
- `--scale`: 缩放比例（默认：1.0）
- `--tolerance`: 颜色容差，值越大颜色合并越激进（默认：10）
- `--min-size`: 最小区域大小，小于此值的区域将被忽略（默认：10）

## 算法说明

1. **图像分割**: 使用洪水填充算法将相似颜色的像素分组
2. **边界检测**: 识别每个颜色区域的边界像素
3. **路径生成**: 将边界点连接成SVG路径
4. **颜色保留**: 保持原始图像的颜色和透明度

## 注意事项

- 适合转换颜色较少、边界清晰的图像
- 复杂的渐变或细节丰富的图像可能效果不佳
- 输出质量取决于参数设置和输入图像特征