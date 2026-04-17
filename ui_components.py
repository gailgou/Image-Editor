import tkinter as tk
from tkinter import messagebox
from PIL import ImageTk
from config import UIConfig, SliderConfig, WindowConfig, FilterConfig
from utils import mouse_hover, mouse_not_hover
from filters import FilterProcessor
from image_processor import ImageAdjustment


class Adjustments(tk.Toplevel):
    """图像调整窗口类"""
    
    def __init__(self, parent, image_copy, modified_img, image_copy_resized, modified_img_resized):
        super().__init__(parent)
        
        self.parent = parent
        self.configure(background=UIConfig.ADJUSTMENTS_WINDOW_COLOR)
        self.geometry(WindowConfig.ADJUSTMENTS_WINDOW_GEOMETRY)
        self.title("Adjustments")
        self.transient(parent)
        self.grab_set()
        
        self.image_copy = image_copy
        self.modified_img = modified_img
        self.image_copy_resized = image_copy_resized
        self.modified_img_resized = modified_img_resized
        
        self.image_adjustment = ImageAdjustment()
        self.modifications = {
            'contrast': self.image_adjustment.default_values['contrast'],
            'sharpness': self.image_adjustment.default_values['sharpness'],
            'brightness': self.image_adjustment.default_values['brightness']
        }
        
        self._create_ui()
    
    def _create_ui(self):
        """创建UI组件"""
        background_color1 = UIConfig.ADJUSTMENTS_WINDOW_COLOR
        title_color = UIConfig.ADJUSTMENTS_TITLE_COLOR
        text_color = UIConfig.ADJUSTMENTS_TEXT_COLOR
        button_bg = UIConfig.ADJUSTMENTS_BUTTON_BG
        button_fg_cancel = UIConfig.ADJUSTMENTS_BUTTON_FG_CANCEL
        button_fg_apply = UIConfig.ADJUSTMENTS_BUTTON_FG_APPLY
        button_font = UIConfig.BUTTON_FONT
        
        f1 = tk.Frame(self, background=background_color1)
        f1.pack(fill="both", expand=True, padx=15, pady=15)
        
        title_label = tk.Label(
            f1, text="Adjustments", 
            background=title_color, 
            foreground='white',
            font=UIConfig.TITLE_FONT, 
            pady=8
        )
        title_label.pack(fill="x")
        
        controls_frame = tk.Frame(f1, background=background_color1)
        controls_frame.pack(fill="both", expand=True, pady=15)
        
        # 对比度控制
        self.contrast_scale = self._create_slider(
            controls_frame, "Contrast",
            SliderConfig.CONTRAST_MIN, SliderConfig.CONTRAST_MAX,
            SliderConfig.CONTRAST_DEFAULT,
            lambda e: self.on_adjust_change(e, 'contrast')
        )
        
        # 锐度控制
        self.sharpness_scale = self._create_slider(
            controls_frame, "Sharpness",
            SliderConfig.SHARPNESS_MIN, SliderConfig.SHARPNESS_MAX,
            SliderConfig.SHARPNESS_DEFAULT,
            lambda e: self.on_adjust_change(e, 'sharpness')
        )
        
        # 亮度控制
        self.brightness_scale = self._create_slider(
            controls_frame, "Brightness",
            SliderConfig.BRIGHTNESS_MIN, SliderConfig.BRIGHTNESS_MAX,
            SliderConfig.BRIGHTNESS_DEFAULT,
            lambda e: self.on_adjust_change(e, 'brightness')
        )
        
        buttons_frame = tk.Frame(f1, background=background_color1)
        buttons_frame.pack(fill="x", pady=15)
        
        cancel_b = tk.Button(
            buttons_frame, text="Cancel", 
            command=self.cancel, 
            relief="raised", 
            background=button_bg,
            foreground=button_fg_cancel, 
            font=button_font, 
            cursor="hand2", 
            padx=30, pady=10,
            activebackground='#fadbd8', 
            bd=3, 
            highlightbackground=button_fg_cancel
        )
        cancel_b.bind("<Enter>", lambda e: mouse_hover(cancel_b, color='#fadbd8'))
        cancel_b.bind("<Leave>", lambda e: mouse_not_hover(cancel_b, color=button_bg))
        cancel_b.pack(side="left", padx=30, expand=True)
        
        apply_b = tk.Button(
            buttons_frame, text="Apply", 
            command=self.apply, 
            relief="raised", 
            background=button_bg,
            foreground=button_fg_apply,
            font=button_font, 
            padx=30, pady=10, 
            cursor="hand2", 
            activebackground='#d4e6f1', 
            bd=3,
            highlightbackground=button_fg_apply
        )
        apply_b.bind("<Enter>", lambda e: mouse_hover(apply_b, color='#d4e6f1'))
        apply_b.bind("<Leave>", lambda e: mouse_not_hover(apply_b, color=button_bg))
        apply_b.pack(side="left", padx=30, expand=True)
    
    def _create_slider(self, parent, label_text, min_val, max_val, default_val, command):
        """创建滑块控件"""
        background_color1 = UIConfig.ADJUSTMENTS_WINDOW_COLOR
        text_color = UIConfig.ADJUSTMENTS_TEXT_COLOR
        
        frame = tk.Frame(parent, background=background_color1)
        frame.pack(fill="x", pady=8)
        
        label = tk.Label(
            frame, text=label_text, 
            font=UIConfig.LABEL_FONT, 
            background=background_color1,
            foreground=text_color, 
            width=10, 
            anchor="w"
        )
        label.pack(side="left", padx=5)
        
        scale = tk.Scale(
            frame, 
            from_=min_val, 
            to=max_val, 
            sliderrelief='raised',
            command=command,
            orient="horizontal", 
            highlightthickness=1, 
            background=background_color1, 
            fg=text_color,
            troughcolor='#dfe6e9', 
            activebackground='#74b9ff', 
            length=200, 
            bd=2
        )
        scale.set(default_val)
        scale.pack(side="left", padx=5)
        
        return scale
    
    def on_adjust_change(self, value, adjustment_type):
        """调整值改变时的处理 - 实时应用效果"""
        im2 = self.image_copy
        im2_resized = self.image_copy_resized
        
        # 应用之前的调整
        for mod_type, mod_value in self.modifications.items():
            if mod_type != adjustment_type and mod_value != self.image_adjustment.default_values[mod_type]:
                if mod_type == 'sharpness':
                    im2 = self.image_adjustment.adjust_sharpness(im2, mod_value)
                    im2_resized = self.image_adjustment.adjust_sharpness(im2_resized, mod_value)
                elif mod_type == 'contrast':
                    im2 = self.image_adjustment.adjust_contrast(im2, mod_value)
                    im2_resized = self.image_adjustment.adjust_contrast(im2_resized, mod_value)
                elif mod_type == 'brightness':
                    im2 = self.image_adjustment.adjust_brightness(im2, mod_value)
                    im2_resized = self.image_adjustment.adjust_brightness(im2_resized, mod_value)
        
        # 应用当前调整
        slider_val = int(value)
        actual_value = self.image_adjustment.slider_to_value(slider_val, adjustment_type)
        
        if adjustment_type == 'sharpness':
            self.modified_img = self.image_adjustment.adjust_sharpness(im2, actual_value)
            self.modified_img_resized = self.image_adjustment.adjust_sharpness(im2_resized, actual_value)
        elif adjustment_type == 'contrast':
            self.modified_img = self.image_adjustment.adjust_contrast(im2, actual_value)
            self.modified_img_resized = self.image_adjustment.adjust_contrast(im2_resized, actual_value)
        elif adjustment_type == 'brightness':
            self.modified_img = self.image_adjustment.adjust_brightness(im2, actual_value)
            self.modified_img_resized = self.image_adjustment.adjust_brightness(im2_resized, actual_value)
        
        self.modifications[adjustment_type] = actual_value
        
        # 更新显示
        im = ImageTk.PhotoImage(self.modified_img_resized)
        self.parent.show_image(modified=im)
    
    def cancel(self):
        """取消调整"""
        self.grab_release()
        im = ImageTk.PhotoImage(self.image_copy_resized)
        self.parent.show_image(modified=im)
        self.destroy()
    
    def apply(self):
        """应用调整"""
        self.grab_release()
        
        # 检查是否有修改
        has_changes = False
        for scale in [self.brightness_scale, self.contrast_scale, self.sharpness_scale]:
            if scale.get() != SliderConfig.CONTRAST_DEFAULT:  # 所有默认值都是50
                has_changes = True
                break
        
        if has_changes:
            self.parent.save_b.configure(state="normal")
        
        self.parent.image_copy = self.modified_img
        self.parent.image_copy_resized = self.modified_img_resized
        
        # 保存当前状态到历史记录
        if hasattr(self.parent, '_save_current_state'):
            self.parent._save_current_state()
        
        im = ImageTk.PhotoImage(self.parent.image_copy_resized)
        self.parent.show_image(modified=im)
        self.destroy()


class Filters(tk.Toplevel):
    """滤镜窗口类 - 优化版：松手时再应用强度效果"""
    
    def __init__(self, parent, image_copy, modified_img, image_copy_resized, modified_img_resized):
        super().__init__(parent)
        
        self.configure(background=UIConfig.FILTERS_WINDOW_COLOR)
        self.geometry(WindowConfig.FILTERS_WINDOW_GEOMETRY)
        self.title("Filters")
        self.transient(parent)
        self.grab_set()
        
        self.filter_ = None
        self.filter_intensity = SliderConfig.FILTER_INTENSITY_DEFAULT
        self.full_filter_img = None
        self.full_filter_img_resized = None
        self.current_filter_button = None
        self.filter_buttons = {}
        
        self.parent = parent
        self.image_copy = image_copy
        self.modified_img = modified_img
        self.image_copy_resized = image_copy_resized
        self.modified_img_resized = modified_img_resized
        
        self.filter_processor = FilterProcessor()
        
        self._create_ui()
    
    def _create_ui(self):
        """创建UI组件"""
        background_color1 = UIConfig.FILTERS_WINDOW_COLOR
        title_color = UIConfig.FILTERS_TITLE_COLOR
        text_color = UIConfig.FILTERS_TEXT_COLOR
        button_normal_color = UIConfig.FILTERS_BUTTON_NORMAL_COLOR
        button_hover_color = UIConfig.FILTERS_BUTTON_HOVER_COLOR
        button_bg = UIConfig.FILTERS_BUTTON_BG
        button_fg_cancel = UIConfig.FILTERS_BUTTON_FG_CANCEL
        button_fg_apply = UIConfig.FILTERS_BUTTON_FG_APPLY
        button_font = UIConfig.BUTTON_FONT
        
        f1 = tk.Frame(self, background=background_color1)
        f1.pack(fill="both", expand=True, padx=15, pady=15)
        
        title_label = tk.Label(
            f1, text="Filters", 
            background=title_color, 
            foreground='white',
            font=UIConfig.TITLE_FONT, 
            pady=8
        )
        title_label.pack(fill="x")
        
        filters_frame = tk.Frame(f1, background=background_color1)
        filters_frame.pack(fill="both", expand=True, pady=15)
        
        # 创建滤镜按钮
        self._create_filter_button(filters_frame, FilterConfig.EMBOSS, button_normal_color, button_hover_color, text_color)
        self._create_filter_button(filters_frame, FilterConfig.GREY, button_normal_color, button_hover_color, text_color)
        self._create_filter_button(filters_frame, FilterConfig.NEGATIVE, button_normal_color, button_hover_color, text_color)
        self._create_filter_button(filters_frame, FilterConfig.GAUSSIAN_BLUR, button_normal_color, button_hover_color, text_color)
        
        # 强度控制区域
        intensity_frame = tk.Frame(f1, background=background_color1)
        intensity_frame.pack(fill="x", pady=10)
        
        intensity_header = tk.Frame(intensity_frame, background=background_color1)
        intensity_header.pack(fill="x")
        
        intensity_label = tk.Label(
            intensity_header, text="Intensity", 
            font=UIConfig.LABEL_FONT, 
            background=background_color1, 
            foreground=text_color
        )
        intensity_label.pack(side="left", padx=5)
        
        self.intensity_value_label = tk.Label(
            intensity_header, 
            text=f"{SliderConfig.FILTER_INTENSITY_DEFAULT}%", 
            font=UIConfig.LABEL_FONT, 
            background=background_color1, 
            foreground=text_color
        )
        self.intensity_value_label.pack(side="right", padx=5)
        
        # 强度滑杆 - 使用延迟应用策略，平衡性能和功能
        self.intensity_scale = tk.Scale(
            intensity_frame, 
            from_=SliderConfig.FILTER_INTENSITY_MIN, 
            to=SliderConfig.FILTER_INTENSITY_MAX, 
            sliderrelief='raised',
            command=self.on_intensity_change,  # 处理值改变事件
            orient="horizontal", 
            highlightthickness=1, 
            background=background_color1, 
            fg=text_color,
            troughcolor='#dfe6e9', 
            activebackground='#74b9ff', 
            length=280, 
            bd=2, 
            state='disabled', 
            showvalue=False
        )
        self.intensity_scale.set(SliderConfig.FILTER_INTENSITY_DEFAULT)
        self.intensity_scale.pack(fill="x", padx=5, pady=5)
        
        # 延迟应用相关配置
        self.intensity_apply_delay = 150  # 150毫秒延迟，可根据需要调整
        self.intensity_apply_id = None  # 用于存储延迟调用的ID
        
        # 清除滤镜按钮
        clear_frame = tk.Frame(f1, background=background_color1)
        clear_frame.pack(fill="x", pady=5)
        
        clear_b = tk.Button(
            clear_frame, 
            text="Clear Filter", 
            font=UIConfig.LABEL_FONT,
            command=self.clear_filter, 
            foreground=button_fg_cancel,
            background=button_bg, 
            padx=20, pady=8,
            cursor="hand2", 
            relief="raised", 
            activebackground='#fadbd8', 
            bd=3,
            highlightbackground=button_fg_cancel
        )
        clear_b.bind("<Enter>", lambda e: mouse_hover(clear_b, color='#fadbd8'))
        clear_b.bind("<Leave>", lambda e: mouse_not_hover(clear_b, color=button_bg))
        clear_b.pack(fill="x", pady=5)
        
        # 底部按钮
        buttons_frame = tk.Frame(f1, background=background_color1)
        buttons_frame.pack(fill="x", pady=15)
        
        cancel_b = tk.Button(
            buttons_frame, 
            text="Cancel", 
            command=self.cancel, 
            background=button_bg,
            foreground=button_fg_cancel, 
            font=button_font, 
            cursor="hand2",
            padx=25, pady=10, 
            relief="raised", 
            activebackground='#fadbd8', 
            bd=3,
            highlightbackground=button_fg_cancel
        )
        cancel_b.bind("<Enter>", lambda e: mouse_hover(cancel_b, color='#fadbd8'))
        cancel_b.bind("<Leave>", lambda e: mouse_not_hover(cancel_b, color=button_bg))
        cancel_b.pack(side="left", expand=True)
        
        apply_b = tk.Button(
            buttons_frame, 
            text="Apply", 
            command=self.apply, 
            background=button_bg,
            foreground=button_fg_apply, 
            font=button_font, 
            padx=25, pady=10,
            cursor="hand2", 
            relief="raised", 
            activebackground='#d4e6f1', 
            bd=3,
            highlightbackground=button_fg_apply
        )
        apply_b.bind("<Enter>", lambda e: mouse_hover(apply_b, color='#d4e6f1'))
        apply_b.bind("<Leave>", lambda e: mouse_not_hover(apply_b, color=button_bg))
        apply_b.pack(side="left", expand=True)
    
    def _create_filter_button(self, parent, filter_key, normal_color, hover_color, text_color):
        """创建滤镜按钮"""
        filter_name = self.filter_processor.get_filter_name(filter_key)
        
        button = tk.Button(
            parent, 
            text=filter_name, 
            font=UIConfig.LABEL_FONT, 
            command=lambda: self.on_filter_select(button, filter_key),
            foreground=text_color, 
            background=normal_color, 
            padx=20, pady=8,
            cursor="hand2", 
            relief="raised", 
            activebackground=hover_color, 
            bd=2
        )
        button.bind("<Enter>", lambda e: mouse_hover(button, color=hover_color))
        button.bind("<Leave>", lambda e: self.on_filter_button_leave(button))
        button.pack(fill="x", pady=5)
        
        self.filter_buttons[filter_key] = button
    
    def on_filter_select(self, button, filter_key):
        """选择滤镜时的处理"""
        # 取消之前的延迟调用
        if self.intensity_apply_id is not None:
            self.after_cancel(self.intensity_apply_id)
            self.intensity_apply_id = None
        
        if self.current_filter_button is not None:
            self.current_filter_button.configure(highlightbackground='#dfe6e9', relief='raised')
        
        self.filter_ = filter_key
        self.current_filter_button = button
        self.filter_intensity = SliderConfig.FILTER_INTENSITY_DEFAULT
        
        button.configure(highlightbackground='#74b9ff', relief='sunken')
        
        # 启用强度滑杆
        self.intensity_scale.configure(state='normal')
        self.intensity_scale.set(SliderConfig.FILTER_INTENSITY_DEFAULT)
        self.intensity_value_label.configure(text=f"{SliderConfig.FILTER_INTENSITY_DEFAULT}%")
        
        # 应用100%滤镜效果
        self.full_filter_img = self.filter_processor.apply_filter(self.image_copy, filter_key)
        self.full_filter_img_resized = self.filter_processor.apply_filter(self.image_copy_resized, filter_key)
        
        # 应用默认强度滤镜
        self.apply_filter_with_intensity()
    
    def apply_filter_with_intensity(self):
        """应用指定强度的滤镜效果"""
        if self.full_filter_img is None or self.full_filter_img_resized is None:
            return
        
        intensity = self.filter_intensity
        self.intensity_value_label.configure(text=f"{intensity}%")
        
        self.modified_img = self.filter_processor.apply_filter_with_intensity(
            self.image_copy, self.full_filter_img, intensity
        )
        self.modified_img_resized = self.filter_processor.apply_filter_with_intensity(
            self.image_copy_resized, self.full_filter_img_resized, intensity
        )
        
        # 更新显示
        im = ImageTk.PhotoImage(self.modified_img_resized)
        self.parent.show_image(modified=im)
    
    def on_intensity_change(self, value):
        """强度滑杆值改变时的处理 - 使用延迟应用策略"""
        if self.full_filter_img is not None:
            # 实时更新显示值
            self.filter_intensity = int(value)
            self.intensity_value_label.configure(text=f"{int(value)}%")
            
            # 取消之前的延迟调用
            if self.intensity_apply_id is not None:
                self.after_cancel(self.intensity_apply_id)
            
            # 设置新的延迟调用
            self.intensity_apply_id = self.after(
                self.intensity_apply_delay, 
                self._apply_filter_intensity
            )
    
    def _apply_filter_intensity(self):
        """实际应用滤镜强度 - 延迟调用的回调函数"""
        if self.full_filter_img is not None:
            self.apply_filter_with_intensity()
            self.intensity_apply_id = None
    
    def clear_filter(self):
        """清除滤镜效果"""
        # 取消之前的延迟调用
        if self.intensity_apply_id is not None:
            self.after_cancel(self.intensity_apply_id)
            self.intensity_apply_id = None
        
        self.filter_ = None
        self.full_filter_img = None
        self.full_filter_img_resized = None
        self.filter_intensity = SliderConfig.FILTER_INTENSITY_DEFAULT
        
        if self.current_filter_button is not None:
            self.current_filter_button.configure(highlightbackground='#dfe6e9', relief='raised')
            self.current_filter_button = None
        
        self.intensity_scale.set(SliderConfig.FILTER_INTENSITY_DEFAULT)
        self.intensity_scale.configure(state='disabled')
        self.intensity_value_label.configure(text=f"{SliderConfig.FILTER_INTENSITY_DEFAULT}%")
        
        self.modified_img = self.image_copy
        self.modified_img_resized = self.image_copy_resized
        
        im = ImageTk.PhotoImage(self.image_copy_resized)
        self.parent.show_image(modified=im)
    
    def on_filter_button_leave(self, button):
        """滤镜按钮鼠标离开时的处理"""
        if self.current_filter_button == button:
            button.configure(highlightbackground='#74b9ff')
        else:
            button.configure(highlightbackground='#dfe6e9')
    
    def cancel(self):
        """取消滤镜"""
        self.grab_release()
        im = ImageTk.PhotoImage(self.image_copy_resized)
        self.parent.show_image(modified=im)
        self.destroy()
    
    def apply(self):
        """应用滤镜"""
        self.grab_release()
        
        self.parent.image_copy = self.modified_img
        self.parent.image_copy_resized = self.modified_img_resized
        
        if self.filter_:
            self.parent.save_b.configure(state="normal")
            
            # 保存当前状态到历史记录
            if hasattr(self.parent, '_save_current_state'):
                self.parent._save_current_state()
        
        im = ImageTk.PhotoImage(self.parent.image_copy_resized)
        self.parent.show_image(modified=im)
        self.destroy()
