import io
from typing import Tuple, Optional
from PIL import Image

class ImageProcessor:
    """图片处理器"""
    
    MAX_DIMENSION = 2048
    MAX_FILE_SIZE = 10 * 1024 * 1024
    SUPPORTED_FORMATS = ['png', 'jpg', 'jpeg', 'gif', 'webp']
    
    def __init__(self):
        self.max_dimension = self.MAX_DIMENSION
        self.max_file_size = self.MAX_FILE_SIZE
        self.supported_formats = self.SUPPORTED_FORMATS
    
    def validate_image(self, image_bytes: bytes, filename: str = "") -> Tuple[bool, Optional[str]]:
        """验证图片"""
        ext = filename.split('.')[-1].lower() if filename else 'unknown'
        
        if ext not in self.supported_formats:
            return False, f"不支持的图片格式: {ext}。支持的格式: {', '.join(self.supported_formats)}"
        
        if len(image_bytes) > self.max_file_size:
            return False, f"图片大小超过限制 ({self.max_file_size // (1024*1024)}MB)"
        
        try:
            img = Image.open(io.BytesIO(image_bytes))
            img.verify()
            return True, None
        except Exception as e:
            return False, f"图片验证失败: {str(e)}"
    
    def process_image(self, image_bytes: bytes) -> Tuple[bytes, dict]:
        """处理图片"""
        img = Image.open(io.BytesIO(image_bytes))
        original_size = img.size
        original_format = img.format
        
        if img.mode == 'RGBA':
            background = Image.new('RGB', img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[3])
            img = background
        
        img = self._resize_if_needed(img)
        
        output = io.BytesIO()
        img.save(output, format='JPEG', quality=85, optimize=True)
        processed_bytes = output.getvalue()
        
        while len(processed_bytes) > self.max_file_size:
            img = img.resize((int(img.size[0] * 0.9), int(img.size[1] * 0.9)), Image.LANCZOS)
            output = io.BytesIO()
            img.save(output, format='JPEG', quality=85, optimize=True)
            processed_bytes = output.getvalue()
        
        metadata = {
            "original_size": original_size,
            "processed_size": img.size,
            "format": original_format,
            "size_bytes": len(processed_bytes),
            "was_resized": original_size != img.size
        }
        
        return processed_bytes, metadata
    
    def _resize_if_needed(self, img: Image.Image) -> Image.Image:
        """如果图片过大则调整尺寸"""
        width, height = img.size
        
        if width > self.max_dimension or height > self.max_dimension:
            if width > height:
                new_width = self.max_dimension
                new_height = int(height * (self.max_dimension / width))
            else:
                new_height = self.max_dimension
                new_width = int(width * (self.max_dimension / height))
            
            img = img.resize((new_width, new_height), Image.LANCZOS)
        
        return img
    
    def get_image_info(self, image_bytes: bytes) -> dict:
        """获取图片信息"""
        try:
            img = Image.open(io.BytesIO(image_bytes))
            return {
                "width": img.width,
                "height": img.height,
                "format": img.format,
                "mode": img.mode,
                "size_bytes": len(image_bytes)
            }
        except Exception:
            return {}


image_processor = ImageProcessor()
