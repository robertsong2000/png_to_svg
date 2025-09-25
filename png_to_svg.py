#!/usr/bin/env python3
import argparse
import sys
from PIL import Image
import numpy as np
import svgwrite
from dataclasses import dataclass
from typing import List, Tuple, Set


@dataclass(frozen=True)
class Point:
    x: int
    y: int


class Region:
    def __init__(self, color: Tuple[int, int, int, int]):
        self.color = color
        self.pixels: Set[Point] = set()
    
    def add_pixel(self, x: int, y: int):
        self.pixels.add(Point(x, y))
    
    def get_bounding_box(self) -> Tuple[int, int, int, int]:
        """获取边界框"""
        if not self.pixels:
            return 0, 0, 0, 0
        
        min_x = min(p.x for p in self.pixels)
        max_x = max(p.x for p in self.pixels)
        min_y = min(p.y for p in self.pixels)
        max_y = max(p.y for p in self.pixels)
        
        return min_x, min_y, max_x - min_x + 1, max_y - min_y + 1
    
    def get_svg_rect(self, scale: float = 1.0):
        """获取SVG矩形"""
        x, y, w, h = self.get_bounding_box()
        if w > 0 and h > 0:
            return x * scale, y * scale, w * scale, h * scale
        return None


class StablePNGToSVGConverter:
    def __init__(self, tolerance: int = 15, min_region_size: int = 20):
        self.tolerance = tolerance
        self.min_region_size = min_region_size
    
    def color_distance(self, color1: Tuple[int, int, int, int], 
                      color2: Tuple[int, int, int, int]) -> float:
        """计算简单的颜色距离"""
        return np.sqrt(sum((a - b) ** 2 for a, b in zip(color1, color2)))
    
    def flood_fill(self, img_array: np.ndarray, start_x: int, start_y: int, 
                   target_color: Tuple[int, int, int, int], visited: np.ndarray) -> Region:
        """洪水填充算法"""
        region = Region(target_color)
        stack = [(start_x, start_y)]
        height, width = img_array.shape[:2]
        
        while stack:
            x, y = stack.pop()
            
            if (x < 0 or x >= width or y < 0 or y >= height or visited[y, x]):
                continue
            
            current_color = tuple(img_array[y, x])
            if self.color_distance(current_color, target_color) > self.tolerance:
                continue
            
            visited[y, x] = True
            region.add_pixel(x, y)
            
            # 添加相邻像素
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                stack.append((x + dx, y + dy))
        
        return region
    
    def find_regions(self, img_array: np.ndarray) -> List[Region]:
        """查找颜色区域"""
        height, width, _ = img_array.shape
        visited = np.zeros((height, width), dtype=bool)
        regions = []
        
        for y in range(height):
            for x in range(width):
                if not visited[y, x]:
                    color = tuple(img_array[y, x])
                    region = self.flood_fill(img_array, x, y, color, visited)
                    
                    if len(region.pixels) >= self.min_region_size:
                        regions.append(region)
        
        return regions
    
    def convert_to_simple_shapes(self, regions: List[Region], scale: float = 1.0) -> List[dict]:
        """将区域转换为简单形状"""
        shapes = []
        
        for region in regions:
            rect_data = region.get_svg_rect(scale)
            if rect_data:
                x, y, w, h = rect_data
                color = f"rgb({region.color[0]},{region.color[1]},{region.color[2]})"
                opacity = region.color[3] / 255.0
                
                shapes.append({
                    'type': 'rect',
                    'x': x,
                    'y': y,
                    'width': w,
                    'height': h,
                    'fill': color,
                    'opacity': opacity
                })
        
        return shapes
    
    def convert(self, input_path: str, output_path: str, scale: float = 1.0):
        """转换PNG到SVG"""
        # 打开PNG图像
        img = Image.open(input_path)
        img = img.convert('RGBA')
        
        # 转换为numpy数组
        img_array = np.array(img)
        
        # 查找颜色区域
        regions = self.find_regions(img_array)
        
        # 创建简单形状
        shapes = self.convert_to_simple_shapes(regions, scale)
        
        # 创建SVG
        width, height = img.size
        svg_width = width * scale
        svg_height = height * scale
        
        dwg = svgwrite.Drawing(output_path, size=(svg_width, svg_height))
        
        # 添加背景
        dwg.add(dwg.rect(insert=(0, 0), size=(svg_width, svg_height), fill='white'))
        
        # 添加形状
        for shape in shapes:
            if shape['type'] == 'rect':
                dwg.add(dwg.rect(
                    insert=(shape['x'], shape['y']),
                    size=(shape['width'], shape['height']),
                    fill=shape['fill'],
                    fill_opacity=shape['opacity']
                ))
        
        # 保存SVG文件
        dwg.save()
        print(f"转换完成: {input_path} -> {output_path}")
        print(f"生成了 {len(shapes)} 个形状")


def main():
    parser = argparse.ArgumentParser(description='稳定版PNG/JPG转SVG工具')
    parser.add_argument('input', help='输入PNG/JPG文件路径')
    parser.add_argument('output', help='输出SVG文件路径')
    parser.add_argument('--scale', type=float, default=1.0, help='缩放比例 (默认: 1.0)')
    parser.add_argument('--tolerance', type=int, default=15, help='颜色容差 (默认: 15)')
    parser.add_argument('--min-size', type=int, default=20, help='最小区域大小 (默认: 20)')
    
    args = parser.parse_args()
    
    converter = StablePNGToSVGConverter(
        tolerance=args.tolerance, 
        min_region_size=args.min_size
    )
    converter.convert(args.input, args.output, args.scale)


if __name__ == '__main__':
    main()