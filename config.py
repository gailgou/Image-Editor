class UIConfig:
    """UI相关配置"""
    
    TOP_TOOLBAR_COLOR = "#2d3436"
    BOTTOM_TOOLBAR_COLOR = "#2d3436"
    BUTTON_NORMAL_COLOR = "#ffffff"
    BUTTON_HOVER_COLOR = "#dfe6e9"
    BUTTON_TEXT_COLOR = "#2d3436"
    BUTTON_PRESSED_COLOR = "#b2bec3"
    BUTTON_BORDER_WIDTH = 2
    BUTTON_RELIEF = "raised"
    CANVAS_BACKGROUND = "#1a1a2e"
    
    ADJUSTMENTS_WINDOW_COLOR = '#ffffff'
    ADJUSTMENTS_TITLE_COLOR = '#0984e3'
    ADJUSTMENTS_TEXT_COLOR = '#2d3436'
    ADJUSTMENTS_BUTTON_FG_CANCEL = '#c0392b'
    ADJUSTMENTS_BUTTON_FG_APPLY = '#2980b9'
    ADJUSTMENTS_BUTTON_BG = 'white'
    
    FILTERS_WINDOW_COLOR = '#ffffff'
    FILTERS_TITLE_COLOR = '#0984e3'
    FILTERS_TEXT_COLOR = '#2d3436'
    FILTERS_BUTTON_NORMAL_COLOR = '#dfe6e9'
    FILTERS_BUTTON_HOVER_COLOR = '#b2bec3'
    FILTERS_BUTTON_FG_CANCEL = '#c0392b'
    FILTERS_BUTTON_FG_APPLY = '#2980b9'
    FILTERS_BUTTON_BG = 'white'
    
    BUTTON_FONT = "Arial 12 bold"
    LABEL_FONT = "lucida 10 bold"
    TITLE_FONT = "lucida 12 bold"


class ImageConfig:
    """图像相关配置"""
    
    MAX_HEIGHT = 812
    MAX_WIDTH = 1220
    ROTATE_DEGREE = 90
    SPLASH_SCREEN_DELAY = 50
    SPLASH_SCREEN_WIDTH = 500
    SPLASH_SCREEN_HEIGHT = 320
    
    SUPPORTED_FORMATS = ['jpg', 'png', 'jpeg', 'heic', 'JPG', 'PNG', 'JPEG', 'HEIC']


class SliderConfig:
    """滑杆相关配置"""
    
    PENCIL_SIZE_MIN = 1
    PENCIL_SIZE_MAX = 15
    PENCIL_SIZE_DEFAULT = 2
    
    CONTRAST_MIN = 0
    CONTRAST_MAX = 100
    CONTRAST_DEFAULT = 50
    CONTRAST_MIN_VALUE = 0.0
    CONTRAST_MAX_VALUE = 2.0
    
    SHARPNESS_MIN = 0
    SHARPNESS_MAX = 100
    SHARPNESS_DEFAULT = 50
    SHARPNESS_MIN_VALUE = 0.0
    SHARPNESS_MAX_VALUE = 6.0
    
    BRIGHTNESS_MIN = 0
    BRIGHTNESS_MAX = 100
    BRIGHTNESS_DEFAULT = 50
    BRIGHTNESS_MIN_VALUE = 0.0
    BRIGHTNESS_MAX_VALUE = 2.0
    
    FILTER_INTENSITY_MIN = 0
    FILTER_INTENSITY_MAX = 100
    FILTER_INTENSITY_DEFAULT = 50
    
    PENCIL_COLOR_DEFAULT = 'red'
    
    WATERMARK_FONT_SIZE_MIN = 10
    WATERMARK_FONT_SIZE_MAX = 200
    WATERMARK_FONT_SIZE_DEFAULT = 36
    WATERMARK_COLOR_DEFAULT = '#ffffff'
    WATERMARK_TEXT_DEFAULT = 'Watermark'


class FilterConfig:
    """滤镜相关配置"""
    
    EMBOSS = 'emboss'
    GREY = 'grey'
    NEGATIVE = 'negative'
    GAUSSIAN_BLUR = 'gaussian blur'
    
    AVAILABLE_FILTERS = [EMBOSS, GREY, NEGATIVE, GAUSSIAN_BLUR]
    FILTER_NAMES = {
        EMBOSS: 'Emboss',
        GREY: 'Grey',
        NEGATIVE: 'Negative',
        GAUSSIAN_BLUR: 'Gaussian Blur'
    }


class WindowConfig:
    """窗口配置"""
    
    ADJUSTMENTS_WINDOW_GEOMETRY = "400x400+600+200"
    FILTERS_WINDOW_GEOMETRY = "350x550+700+200"


class BackgroundConfig:
    """背景功能配置"""
    
    COMMON_RATIOS = [
        ('1:1', (1080, 1080)),
        ('4:3', (1440, 1080)),
        ('16:9', (1920, 1080)),
        ('3:2', (1440, 960)),
        ('2:3', (960, 1440)),
        ('9:16', (1080, 1920)),
    ]
    
    DEFAULT_BACKGROUND_COLOR = '#000000'
    DEFAULT_RATIO = '1:1'
