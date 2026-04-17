import tkinter as tk
from tkinter import colorchooser, messagebox
from PIL import ImageDraw, Image, ImageTk
from config import UIConfig, BackgroundConfig, ImageConfig
from utils import mouse_hover, mouse_not_hover


class BackgroundTool:
    """背景工具类，负责处理背景添加功能"""
    
    def __init__(self, parent, image_canvas):
        """
        初始化背景工具
        
        Args:
            parent: 父窗口
            image_canvas: 图像画布
        """
        self.parent = parent
        self.image_canvas = image_canvas
        
        self.background_active = False
        self.background_color = BackgroundConfig.DEFAULT_BACKGROUND_COLOR
        self.selected_ratio = BackgroundConfig.DEFAULT_RATIO
        
        self.current_image_size = None
        self.current_resized_image_size = None
        self.image_x_co = None
        self.image_y_co = None
        
        self.image_before_background = None
        self.preview_image = None
        
        self.background_toolbar = None
        self.background_b = None
        self.background_cancel = None
        self.background_apply = None
        self.color_chooser_button = None
        self.ratio_var = None
        self.ratio_buttons = {}
        
        self.crop_b = None
        self.draw_b = None
        self.adjust_b = None
        self.filter_b = None
        self.watermark_b = None
        self.reset_b = None
        self.undo_b = None
        self.redo_b = None
        self.open_image_button = None
        self.delete_b = None
        self.rotate_b = None
        self.flip_b = None
        
        self.checked_icon = None
        self.unchecked_icon = None
        self.color_picker_icon = None
    
    def set_buttons(self, background_b, crop_b, draw_b, adjust_b, filter_b, watermark_b,
                     reset_b, undo_b, redo_b, open_image_button, delete_b, rotate_b, flip_b):
        """设置相关按钮引用"""
        self.background_b = background_b
        self.crop_b = crop_b
        self.draw_b = draw_b
        self.adjust_b = adjust_b
        self.filter_b = filter_b
        self.watermark_b = watermark_b
        self.reset_b = reset_b
        self.undo_b = undo_b
        self.redo_b = redo_b
        self.open_image_button = open_image_button
        self.delete_b = delete_b
        self.rotate_b = rotate_b
        self.flip_b = flip_b
    
    def set_icons(self, checked_icon, unchecked_icon, color_picker_icon):
        """设置图标引用"""
        self.checked_icon = checked_icon
        self.unchecked_icon = unchecked_icon
        self.color_picker_icon = color_picker_icon
    
    def update_image_info(self, image_before_background, current_image_size, 
                          current_resized_image_size, image_x_co, image_y_co):
        """更新图像信息"""
        self.image_before_background = image_before_background
        self.current_image_size = current_image_size
        self.current_resized_image_size = current_resized_image_size
        self.image_x_co = image_x_co
        self.image_y_co = image_y_co
    
    def create_background_toolbar(self, parent_frame, after_frame):
        """创建背景工具栏"""
        self.background_toolbar = tk.Frame(
            parent_frame, 
            background=UIConfig.TOP_TOOLBAR_COLOR, 
            height=80
        )
        self.background_toolbar.pack_propagate(False)
        
        top_row = tk.Frame(self.background_toolbar, background=UIConfig.TOP_TOOLBAR_COLOR)
        top_row.pack(fill="x", padx=5, pady=5)
        
        ratio_label = tk.Label(
            top_row, text="Ratio:", 
            font=UIConfig.LABEL_FONT,
            background=UIConfig.TOP_TOOLBAR_COLOR, 
            foreground='#ffffff'
        )
        ratio_label.pack(side="left", padx=5)
        
        self.ratio_var = tk.StringVar(value=self.selected_ratio)
        
        for ratio_name, ratio_size in BackgroundConfig.COMMON_RATIOS:
            display_text = f"{ratio_name} ({ratio_size[0]}×{ratio_size[1]})"
            rb = tk.Radiobutton(
                top_row, text=display_text,
                variable=self.ratio_var, value=ratio_name,
                background=UIConfig.TOP_TOOLBAR_COLOR,
                foreground='#ffffff',
                selectcolor='#73B5FA',
                activebackground=UIConfig.TOP_TOOLBAR_COLOR,
                activeforeground='#ffffff',
                command=self._on_ratio_change,
                cursor="hand2"
            )
            rb.pack(side="left", padx=5)
            self.ratio_buttons[ratio_name] = rb
        
        bottom_row = tk.Frame(self.background_toolbar, background=UIConfig.TOP_TOOLBAR_COLOR)
        bottom_row.pack(fill="x", padx=5, pady=5)
        
        self.color_chooser_button = tk.Button(
            bottom_row, 
            image=self.color_picker_icon, 
            text="Background Color",
            font=UIConfig.LABEL_FONT, 
            cursor="hand2", 
            background=UIConfig.BUTTON_NORMAL_COLOR,
            foreground=UIConfig.BUTTON_TEXT_COLOR, 
            bd=2, 
            command=self.choose_color,
            compound="left", 
            padx=10, pady=5, 
            activebackground=UIConfig.BUTTON_HOVER_COLOR,
            relief="raised"
        )
        self.color_chooser_button.bind("<Enter>", lambda e: mouse_hover(self.color_chooser_button, color=UIConfig.BUTTON_HOVER_COLOR))
        self.color_chooser_button.bind("<Leave>", lambda e: mouse_not_hover(self.color_chooser_button, color=UIConfig.BUTTON_NORMAL_COLOR))
        self.color_chooser_button.pack(side="left", padx=5)
        
        self.color_preview = tk.Frame(
            bottom_row, 
            width=30, 
            height=30, 
            background=self.background_color,
            bd=2,
            relief="sunken"
        )
        self.color_preview.pack(side="left", padx=5)
        
        tk.Frame(bottom_row, width=2, background="#1a252f").pack(side="left", fill="y", padx=10)
        
        self.background_cancel = tk.Button(
            bottom_row, text="Cancel",
            font="Arial 12 bold", cursor="hand2", 
            background="white", foreground="#c0392b", 
            bd=3, command=self.cancel_background,
            padx=20, pady=8, 
            activebackground="#fadbd8", 
            relief="raised",
            highlightbackground="#c0392b"
        )
        self.background_cancel.bind("<Enter>", lambda e: mouse_hover(self.background_cancel, color="#fadbd8"))
        self.background_cancel.bind("<Leave>", lambda e: mouse_not_hover(self.background_cancel, color="white"))
        self.background_cancel.pack(side="left", padx=5)
        
        self.background_apply = tk.Button(
            bottom_row, text="Apply",
            font="Arial 12 bold", cursor="hand2", 
            background="white", foreground="#2980b9", 
            bd=3, command=self.apply_background,
            padx=20, pady=8, 
            activebackground="#d4e6f1", 
            relief="raised",
            highlightbackground="#2980b9"
        )
        self.background_apply.bind("<Enter>", lambda e: mouse_hover(self.background_apply, color="#d4e6f1"))
        self.background_apply.bind("<Leave>", lambda e: mouse_not_hover(self.background_apply, color="white"))
        self.background_apply.pack(side="left", padx=5)
    
    def _on_ratio_change(self):
        """比例变化时的处理"""
        self.selected_ratio = self.ratio_var.get()
        self._update_preview()
    
    def choose_color(self):
        """选择颜色"""
        color = colorchooser.askcolor(initialcolor=self.background_color)
        if color[0]:
            self.background_color = color[1]
            self.color_preview.configure(background=self.background_color)
            self._update_preview()
    
    def _disable_other_buttons(self):
        """禁用其他功能按钮"""
        if self.crop_b:
            self.crop_b.configure(state="disabled")
        if self.draw_b:
            self.draw_b.configure(state="disabled")
        if self.adjust_b:
            self.adjust_b.configure(state="disabled")
        if self.filter_b:
            self.filter_b.configure(state="disabled")
        if self.watermark_b:
            self.watermark_b.configure(state="disabled")
        if self.reset_b:
            self.reset_b.configure(state="disabled")
        if self.undo_b:
            self.undo_b.configure(state="disabled")
        if self.redo_b:
            self.redo_b.configure(state="disabled")
        if self.open_image_button:
            self.open_image_button.configure(state="disabled")
        if self.delete_b:
            self.delete_b.configure(state="disabled")
        if self.rotate_b:
            self.rotate_b.configure(state="disabled")
        if self.flip_b:
            self.flip_b.configure(state="disabled")
    
    def _enable_other_buttons(self):
        """启用其他功能按钮"""
        if self.crop_b:
            self.crop_b.configure(state="normal")
        if self.draw_b:
            self.draw_b.configure(state="normal")
        if self.adjust_b:
            self.adjust_b.configure(state="normal")
        if self.filter_b:
            self.filter_b.configure(state="normal")
        if self.watermark_b:
            self.watermark_b.configure(state="normal")
        if self.reset_b:
            self.reset_b.configure(state="normal")
        if self.open_image_button:
            self.open_image_button.configure(state="normal")
        if self.delete_b:
            self.delete_b.configure(state="normal")
        if self.rotate_b:
            self.rotate_b.configure(state="normal")
        if self.flip_b:
            self.flip_b.configure(state="normal")
        
        if self.parent and hasattr(self.parent, '_update_undo_redo_buttons'):
            self.parent._update_undo_redo_buttons()
    
    def _get_ratio_size(self, ratio_name):
        """获取比例对应的尺寸"""
        for name, size in BackgroundConfig.COMMON_RATIOS:
            if name == ratio_name:
                return size
        return BackgroundConfig.COMMON_RATIOS[0][1]
    
    def _calculate_background_size(self, base_size, ratio_size):
        """
        计算背景尺寸，保持比例但根据图片尺寸调整
        
        Args:
            base_size: 基础尺寸（图片尺寸）
            ratio_size: 比例尺寸（如 (1080, 1080)）
        
        Returns:
            背景尺寸 (width, height)
        """
        base_width, base_height = base_size
        ratio_width, ratio_height = ratio_size
        
        ratio = ratio_width / ratio_height
        
        if base_width >= base_height:
            bg_width = base_width
            bg_height = int(bg_width / ratio)
            if bg_height < base_height:
                bg_height = base_height
                bg_width = int(bg_height * ratio)
        else:
            bg_height = base_height
            bg_width = int(bg_height * ratio)
            if bg_width < base_width:
                bg_width = base_width
                bg_height = int(bg_width / ratio)
        
        return (bg_width, bg_height)
    
    def _create_background_image(self, original_image, background_color, ratio_size):
        """
        创建带背景的图像
        
        Args:
            original_image: 原始图像
            background_color: 背景颜色
            ratio_size: 比例尺寸
        
        Returns:
            带背景的新图像
        """
        bg_size = self._calculate_background_size(original_image.size, ratio_size)
        
        if original_image.mode == 'RGBA':
            background = Image.new('RGBA', bg_size, background_color)
            original_image = original_image.convert('RGBA')
        else:
            background = Image.new('RGB', bg_size, background_color)
            original_image = original_image.convert('RGB')
        
        img_width, img_height = original_image.size
        bg_width, bg_height = bg_size
        
        scale_width = bg_width / img_width
        scale_height = bg_height / img_height
        scale = min(scale_width, scale_height)
        
        new_width = int(img_width * scale)
        new_height = int(img_height * scale)
        
        resized_image = original_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        x_offset = (bg_width - new_width) // 2
        y_offset = (bg_height - new_height) // 2
        
        if resized_image.mode == 'RGBA':
            background.paste(resized_image, (x_offset, y_offset), resized_image)
        else:
            background.paste(resized_image, (x_offset, y_offset))
        
        return background
    
    def _update_preview(self):
        """更新预览"""
        if not self.background_active:
            return
        
        ratio_size = self._get_ratio_size(self.selected_ratio)
        
        img_with_bg = self._create_background_image(
            self.image_before_background,
            self.background_color,
            ratio_size
        )
        
        canvas_width = self.image_canvas.winfo_width()
        canvas_height = self.image_canvas.winfo_height()
        
        if canvas_width <= 1:
            canvas_width = self.parent.winfo_screenwidth()
        if canvas_height <= 1:
            canvas_height = self.parent.winfo_screenheight() - 100
        
        display_img = img_with_bg.copy()
        display_img.thumbnail((canvas_width, canvas_height))
        
        self.preview_image = ImageTk.PhotoImage(display_img)
        
        self.image_canvas.delete("all")
        
        display_width, display_height = display_img.size
        x_co = (canvas_width - display_width) // 2
        y_co = (canvas_height - display_height) // 2
        
        self.image_canvas.create_image(x_co, y_co, image=self.preview_image, anchor="nw")
        
        self._current_preview_size = img_with_bg.size
    
    def activate_background(self):
        """激活背景模式"""
        if not self.background_active:
            self.image_before_background = self.parent.image_copy.copy()
            
            self.image_canvas.configure(cursor='arrow')
            self.background_b.configure(image=self.checked_icon)
            
            self.background_toolbar.pack(after=self.parent.top_toolbar, fill="x")
            
            self._disable_other_buttons()
            
            print("background activated..")
            self.background_active = True
            
            self._update_preview()
        else:
            self._deactivate_background()
    
    def _deactivate_background(self):
        """取消背景模式"""
        self.image_canvas.configure(cursor='arrow')
        self.background_b.configure(image=self.unchecked_icon)
        print("background deactivated..")
        self.background_active = False
        
        self.background_toolbar.pack_forget()
        
        self._enable_other_buttons()
        
        self.preview_image = None
    
    def apply_background(self):
        """应用背景"""
        ratio_size = self._get_ratio_size(self.selected_ratio)
        
        img_with_bg = self._create_background_image(
            self.image_before_background,
            self.background_color,
            ratio_size
        )
        
        self.parent.image_copy = img_with_bg
        
        display_img = img_with_bg.copy()
        max_width = ImageConfig.MAX_WIDTH
        max_height = ImageConfig.MAX_HEIGHT
        display_img.thumbnail((max_width, max_height))
        
        self.parent.image_copy_resized = display_img
        
        self.parent.current_image_size = img_with_bg.size
        self.parent.current_resized_image_size = display_img.size
        
        self._deactivate_background()
        
        im = ImageTk.PhotoImage(self.parent.image_copy_resized)
        self.parent.show_image(modified=im)
        
        self.parent.save_b.configure(state="normal")
        
        if hasattr(self.parent, 'save_history'):
            self.parent.save_history()
    
    def cancel_background(self):
        """取消背景"""
        self._deactivate_background()
        
        self.image_before_background = None
        
        im = ImageTk.PhotoImage(self.parent.image_copy_resized)
        self.parent.show_image(modified=im)
    
    def cleanup(self):
        """清理背景状态（用于保存时）"""
        if self.background_active:
            self._deactivate_background()
    
    def reset(self):
        """重置背景状态"""
        if self.background_active:
            self._deactivate_background()
            self.image_before_background = self.parent.image_copy