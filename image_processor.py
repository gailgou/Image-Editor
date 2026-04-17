from PIL import ImageEnhance, Image
import imagehash
from config import ImageConfig, SliderConfig


class ImageAdjustment:
    """图像调整类，负责处理对比度、锐度、亮度等调整"""
    
    def __init__(self):
        self.default_values = {
            'contrast': 1.0,
            'sharpness': 1.0,
            'brightness': 1.0
        }
    
    def adjust_contrast(self, image, value):
        """
        调整图像对比度
        
        Args:
            image: PIL Image对象
            value: 对比度值 (0.0-2.0)
        
        Returns:
            调整后的PIL Image对象
        """
        enhancer = ImageEnhance.Contrast(image)
        return enhancer.enhance(value)
    
    def adjust_sharpness(self, image, value):
        """
        调整图像锐度
        
        Args:
            image: PIL Image对象
            value: 锐度值 (0.0-6.0)
        
        Returns:
            调整后的PIL Image对象
        """
        enhancer = ImageEnhance.Sharpness(image)
        return enhancer.enhance(value)
    
    def adjust_brightness(self, image, value):
        """
        调整图像亮度
        
        Args:
            image: PIL Image对象
            value: 亮度值 (0.0-2.0)
        
        Returns:
            调整后的PIL Image对象
        """
        enhancer = ImageEnhance.Brightness(image)
        return enhancer.enhance(value)
    
    def slider_to_value(self, slider_value, adjustment_type):
        """
        将滑杆值(0-100)转换为实际调整值
        
        Args:
            slider_value: 滑杆值 (0-100)
            adjustment_type: 调整类型 ('contrast', 'sharpness', 'brightness')
        
        Returns:
            实际调整值
        """
        if adjustment_type == 'contrast':
            min_val = SliderConfig.CONTRAST_MIN_VALUE
            max_val = SliderConfig.CONTRAST_MAX_VALUE
            return min_val + (max_val - min_val) * (slider_value / 100.0)
        elif adjustment_type == 'sharpness':
            min_val = SliderConfig.SHARPNESS_MIN_VALUE
            max_val = SliderConfig.SHARPNESS_MAX_VALUE
            return min_val + (max_val - min_val) * (slider_value / 100.0)
        elif adjustment_type == 'brightness':
            min_val = SliderConfig.BRIGHTNESS_MIN_VALUE
            max_val = SliderConfig.BRIGHTNESS_MAX_VALUE
            return min_val + (max_val - min_val) * (slider_value / 100.0)
        return 1.0
    
    def apply_multiple_adjustments(self, image, adjustments):
        """
        应用多个调整
        
        Args:
            image: PIL Image对象
            adjustments: 调整字典，如 {'contrast': 1.0, 'sharpness': 1.5}
        
        Returns:
            调整后的PIL Image对象
        """
        result = image.copy()
        
        for adj_type, value in adjustments.items():
            if adj_type == 'contrast' and value != self.default_values[adj_type]:
                result = self.adjust_contrast(result, value)
            elif adj_type == 'sharpness' and value != self.default_values[adj_type]:
                result = self.adjust_sharpness(result, value)
            elif adj_type == 'brightness' and value != self.default_values[adj_type]:
                result = self.adjust_brightness(result, value)
        
        return result


class ImageTransformation:
    """图像变换类，负责处理旋转、翻转、裁剪等变换"""
    
    def rotate(self, image, degree):
        """
        旋转图像
        
        Args:
            image: PIL Image对象
            degree: 旋转角度
        
        Returns:
            旋转后的PIL Image对象
        """
        return image.rotate(-degree, expand=True)
    
    def mirror(self, image):
        """
        水平翻转图像
        
        Args:
            image: PIL Image对象
        
        Returns:
            翻转后的PIL Image对象
        """
        return image.transpose(Image.FLIP_LEFT_RIGHT)
    
    def crop(self, image, coords):
        """
        裁剪图像
        
        Args:
            image: PIL Image对象
            coords: 裁剪坐标 (x1, y1, x2, y2)
        
        Returns:
            裁剪后的PIL Image对象
        """
        return image.crop(coords)


class ImageComparison:
    """图像比较类，负责处理图像哈希比较"""
    
    @staticmethod
    def get_image_hash(image):
        """
        获取图像的平均哈希值
        
        Args:
            image: PIL Image对象
        
        Returns:
            图像哈希值
        """
        return imagehash.average_hash(image)
    
    @staticmethod
    def compare_images(image1, image2):
        """
        比较两个图像是否相同
        
        Args:
            image1: 第一个PIL Image对象
            image2: 第二个PIL Image对象
        
        Returns:
            True如果图像相同，False否则
        """
        hash1 = imagehash.average_hash(image1)
        hash2 = imagehash.average_hash(image2)
        return hash1 == hash2


class ImageResizer:
    """图像大小调整类"""
    
    def __init__(self, max_width=ImageConfig.MAX_WIDTH, max_height=ImageConfig.MAX_HEIGHT):
        self.max_width = max_width
        self.max_height = max_height
    
    def resize_with_thumbnail(self, image):
        """
        使用缩略图方式调整图像大小
        
        Args:
            image: PIL Image对象
        
        Returns:
            调整大小后的PIL Image对象
        """
        image.thumbnail((self.max_width, self.max_height))
        return image
    
    def resize_to_size(self, image, size):
        """
        调整图像到指定大小
        
        Args:
            image: PIL Image对象
            size: 目标大小 (width, height)
        
        Returns:
            调整大小后的PIL Image对象
        """
        return image.resize(size, Image.Resampling.LANCZOS)
