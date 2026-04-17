from PIL import Image, ImageFilter, ImageOps
from config import FilterConfig, SliderConfig


class FilterProcessor:
    """滤镜处理器类，负责处理各种滤镜效果"""
    
    def __init__(self):
        self.available_filters = FilterConfig.AVAILABLE_FILTERS
        self.filter_names = FilterConfig.FILTER_NAMES
    
    def apply_filter(self, image, filter_name):
        """
        应用指定滤镜到图像
        
        Args:
            image: PIL Image对象
            filter_name: 滤镜名称
        
        Returns:
            应用滤镜后的PIL Image对象
        """
        if filter_name == FilterConfig.EMBOSS:
            return image.filter(ImageFilter.EMBOSS)
        elif filter_name == FilterConfig.GREY:
            return ImageOps.grayscale(image)
        elif filter_name == FilterConfig.NEGATIVE:
            return ImageOps.invert(image.convert('RGB'))
        elif filter_name == FilterConfig.GAUSSIAN_BLUR:
            return image.filter(ImageFilter.GaussianBlur)
        else:
            return image
    
    def apply_filter_with_intensity(self, original_image, filtered_image, intensity):
        """
        应用指定强度的滤镜效果
        
        Args:
            original_image: 原始PIL Image对象
            filtered_image: 应用100%滤镜的PIL Image对象
            intensity: 强度值 (0-100)
        
        Returns:
            应用指定强度滤镜后的PIL Image对象
        """
        if intensity <= SliderConfig.FILTER_INTENSITY_MIN:
            return original_image
        elif intensity >= SliderConfig.FILTER_INTENSITY_MAX:
            return filtered_image
        else:
            alpha = intensity / 100.0
            original_rgb = original_image.convert('RGB')
            filtered_rgb = filtered_image.convert('RGB')
            return Image.blend(original_rgb, filtered_rgb, alpha)
    
    def get_filter_name(self, filter_key):
        """获取滤镜的显示名称"""
        return self.filter_names.get(filter_key, filter_key)
