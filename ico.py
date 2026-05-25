from PIL import Image
import os
import struct
import io

def create_multi_size_ico(input_image_path, output_ico_path):
    """
    从单个图片生成多尺寸 ICO 文件
    
    参数：
        input_image_path: 输入图片路径（PNG/JPG 等）
        output_ico_path: 输出 ICO 文件路径
    """
    # 定义需要的尺寸
    sizes = [
        (16, 16),    # 小图标
        (24, 24),    # 任务栏
        (32, 32),    # 标准
        (48, 48),    # 中等
        (64, 64),    # 大图标
        (128, 128),  # 特大
        (256, 256)   # 高清
    ]
    
    try:
        # 1. 打开原始图片
        original_img = Image.open(input_image_path)
        
        # 2. 确保原始图片是 RGBA 模式（支持透明度）
        if original_img.mode != 'RGBA':
            if original_img.mode == 'RGB':
                original_img = original_img.convert('RGBA')
            else:
                original_img = original_img.convert('RGB').convert('RGBA')
        
        # 3. 生成不同尺寸的图片
        images = []
        for size in sizes:
            resized_img = original_img.resize(size, Image.Resampling.LANCZOS)
            images.append(resized_img)
        
        # 4. 手动构建 ICO 文件
        # ICO 文件格式：ICONDIR + ICONDIRENTRY * n + 图片数据
        with open(output_ico_path, 'wb') as f:
            # 写入 ICONDIR (6 bytes)
            f.write(struct.pack('<HHH', 0, 1, len(images)))
            
            # 准备图片数据
            image_data = []
            offsets = []
            current_offset = 6 + len(images) * 16  # ICONDIR + ICONDIRENTRIES
            
            for img in images:
                # 将图片保存为PNG格式的字节流
                png_bytes = io.BytesIO()
                img.save(png_bytes, format='PNG')
                png_data = png_bytes.getvalue()
                image_data.append(png_data)
                
                # 记录偏移量
                offsets.append(current_offset)
                current_offset += len(png_data)
            
            # 写入 ICONDIRENTRY (每个16 bytes)
            for img, png_data, offset in zip(images, image_data, offsets):
                width = img.width if img.width < 256 else 0
                height = img.height if img.height < 256 else 0
                f.write(struct.pack('<BBBBHHII',
                    width,           # 宽度 (0表示256)
                    height,          # 高度 (0表示256)
                    0,               # 调色板颜色数
                    0,               # 保留字段
                    1,               # 颜色平面数
                    32,              # 每像素位数
                    len(png_data),   # 图片数据大小
                    offset           # 图片数据偏移
                ))
            
            # 写入图片数据
            for png_data in image_data:
                f.write(png_data)
        
        # 获取文件大小
        file_size = os.path.getsize(output_ico_path)
        
        print(f"[OK] ICO 文件已生成: {output_ico_path}")
        print(f"文件大小: {file_size:,} 字节 ({file_size/1024:.1f} KB)")
        print("包含尺寸:", ', '.join([f"{w}x{h}" for w, h in sizes]))
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 生成失败: {e}")
        import traceback
        traceback.print_exc()
        return False

# 使用示例
if __name__ == "__main__":
    create_multi_size_ico("logo.jpeg", "app.ico")
