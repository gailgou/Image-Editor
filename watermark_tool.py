import tkinter as tk
from tkinter import colorchooser, messagebox
from PIL import ImageDraw, Image, ImageTk, ImageFont
from config import UIConfig, SliderConfig
from utils import mouse_hover, mouse_not_hover
import platform


class WatermarkTool:
    """文字水印工具类，负责处理文字水印功能"""
    
    def __init__(self, parent, image_canvas):
        """
        初始化文字水印工具
        
        Args:
            parent: 父窗口
            image_canvas: 图像画布
        """
        self.parent = parent
        self.image_canvas = image_canvas
        
        self.watermark_active = False
        self.watermark_text = SliderConfig.WATERMARK_TEXT_DEFAULT
        self.font_size = SliderConfig.WATERMARK_FONT_SIZE_DEFAULT
        self.watermark_color = SliderConfig.WATERMARK_COLOR_DEFAULT
        
        self.watermark_x = 0
        self.watermark_y = 0
        
        self.watermark_canvas_item = None
        self.dragging = False
        self.drag_start_x = 0
        self.drag_start_y = 0
        
        self.current_image_size = None
        self.current_resized_image_size = None
        self.image_x_co = None
        self.image_y_co = None
        
        self.image_before_watermark = None
        
        self.watermark_toolbar = None
        self.watermark_b = None
        self.font_size_scale = None
        self.color_chooser_button = None
        self.text_input = None
        self.watermark_cancel = None
        self.watermark_apply = None
        
        self.crop_b = None
        self.draw_b = None
        self.adjust_b = None
        self.filter_b = None
        self.background_b = None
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
    
    def set_buttons(self, watermark_b, crop_b, draw_b, adjust_b, filter_b, background_b,
                     reset_b, undo_b, redo_b, open_image_button, delete_b, rotate_b, flip_b):
        """设置相关按钮引用"""
        self.watermark_b = watermark_b
        self.crop_b = crop_b
        self.draw_b = draw_b
        self.adjust_b = adjust_b
        self.filter_b = filter_b
        self.background_b = background_b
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
    
    def update_image_info(self, image_before_watermark, current_image_size, 
                          current_resized_image_size, image_x_co, image_y_co):
        """更新图像信息"""
        self.image_before_watermark = image_before_watermark
        self.current_image_size = current_image_size
        self.current_resized_image_size = current_resized_image_size
        self.image_x_co = image_x_co
        self.image_y_co = image_y_co
    
    def create_watermark_toolbar(self, parent_frame, after_frame):
        """创建水印工具栏"""
        self.watermark_toolbar = tk.Frame(
            parent_frame, 
            background=UIConfig.TOP_TOOLBAR_COLOR, 
            height=60
        )
        self.watermark_toolbar.pack_propagate(False)
        
        text_label = tk.Label(
            self.watermark_toolbar, text="Text:", 
            font=UIConfig.LABEL_FONT,
            background=UIConfig.TOP_TOOLBAR_COLOR, 
            foreground='#ffffff'
        )
        text_label.pack(side="left", padx=5)
        
        self.text_input = tk.Entry(
            self.watermark_toolbar,
            font=UIConfig.LABEL_FONT,
            width=20
        )
        self.text_input.insert(0, self.watermark_text)
        self.text_input.bind('<Return>', self.on_text_change)
        self.text_input.bind('<KeyRelease>', self.on_text_change)
        self.text_input.bind('<FocusOut>', self.on_text_change)
        self.text_input.pack(side="left", padx=5)
        
        font_size_label = tk.Label(
            self.watermark_toolbar, text="Size:", 
            font=UIConfig.LABEL_FONT,
            background=UIConfig.TOP_TOOLBAR_COLOR, 
            foreground='#ffffff'
        )
        font_size_label.pack(side="left", padx=5)
        
        self.font_size_scale = tk.Scale(
            self.watermark_toolbar, 
            from_=SliderConfig.WATERMARK_FONT_SIZE_MIN, 
            to=SliderConfig.WATERMARK_FONT_SIZE_MAX, 
            sliderrelief='flat',
            orient="horizontal", 
            fg='#ffffff', 
            highlightthickness=0,
            command=self.change_font_size, 
            cursor="hand2",
            background=UIConfig.TOP_TOOLBAR_COLOR,
            troughcolor='#73B5FA', 
            activebackground='#1065BF'
        )
        self.font_size_scale.set(self.font_size)
        self.font_size_scale.pack(side="left", padx=5)
        
        self.color_chooser_button = tk.Button(
            self.watermark_toolbar, 
            image=self.color_picker_icon, 
            text="Color",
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
        self.color_chooser_button.pack(side="left", padx=10)
        
        tk.Frame(self.watermark_toolbar, width=2, background="#1a252f").pack(side="left", fill="y", padx=10)
        
        self.watermark_cancel = tk.Button(
            self.watermark_toolbar, text="Cancel",
            font="Arial 12 bold", cursor="hand2", 
            background="white", foreground="#c0392b", 
            bd=3, command=self.cancel_watermark,
            padx=20, pady=8, 
            activebackground="#fadbd8", 
            relief="raised",
            highlightbackground="#c0392b"
        )
        self.watermark_cancel.bind("<Enter>", lambda e: mouse_hover(self.watermark_cancel, color="#fadbd8"))
        self.watermark_cancel.bind("<Leave>", lambda e: mouse_not_hover(self.watermark_cancel, color="white"))
        self.watermark_cancel.pack(side="left", padx=5)
        
        self.watermark_apply = tk.Button(
            self.watermark_toolbar, text="Apply",
            font="Arial 12 bold", cursor="hand2", 
            background="white", foreground="#2980b9", 
            bd=3, command=self.apply_watermark,
            padx=20, pady=8, 
            activebackground="#d4e6f1", 
            relief="raised",
            highlightbackground="#2980b9"
        )
        self.watermark_apply.bind("<Enter>", lambda e: mouse_hover(self.watermark_apply, color="#d4e6f1"))
        self.watermark_apply.bind("<Leave>", lambda e: mouse_not_hover(self.watermark_apply, color="white"))
        self.watermark_apply.pack(side="left", padx=5)
    
    def on_text_change(self, event=None):
        """文字输入变化时的处理"""
        self.watermark_text = self.text_input.get()
        self._update_watermark_display()
    
    def change_font_size(self, size):
        """改变字体大小"""
        self.font_size = int(size)
        self._update_watermark_display()
    
    def choose_color(self):
        """选择颜色"""
        color = colorchooser.askcolor(initialcolor=self.watermark_color)
        if color[0]:
            self.watermark_color = color[1]
            self._update_watermark_display()
    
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
        if self.background_b:
            self.background_b.configure(state="disabled")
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
        if self.background_b:
            self.background_b.configure(state="normal")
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
    
    def activate_watermark(self):
        """激活水印模式"""
        if not self.watermark_active:
            self.image_before_watermark = self.parent.image_copy.copy()
            
            if self.current_resized_image_size and self.image_x_co is not None:
                self.watermark_x = self.image_x_co + self.current_resized_image_size[0] // 2
                self.watermark_y = self.image_y_co + self.current_resized_image_size[1] // 2
            
            self.image_canvas.configure(cursor='fleur')
            self.watermark_b.configure(image=self.checked_icon)
            
            self.watermark_toolbar.pack(after=self.parent.top_toolbar, fill="x")
            
            self._disable_other_buttons()
            
            self.image_canvas.bind('<Button-1>', self._on_watermark_click)
            self.image_canvas.bind('<B1-Motion>', self._on_watermark_drag)
            self.image_canvas.bind('<ButtonRelease-1>', self._on_watermark_release)
            
            print("watermark activated..")
            self.watermark_active = True
            
            self._update_watermark_display()
        else:
            self._deactivate_watermark()
    
    def _deactivate_watermark(self):
        """取消水印模式"""
        if self.watermark_canvas_item:
            self.image_canvas.delete(self.watermark_canvas_item)
            self.watermark_canvas_item = None
        
        self.image_canvas.configure(cursor='arrow')
        self.watermark_b.configure(image=self.unchecked_icon)
        print("watermark deactivated..")
        self.watermark_active = False
        
        self.watermark_toolbar.pack_forget()
        
        self._enable_other_buttons()
        
        self.image_canvas.unbind('<Button-1>')
        self.image_canvas.unbind('<B1-Motion>')
        self.image_canvas.unbind('<ButtonRelease-1>')
    
    def _update_watermark_display(self):
        """更新水印显示"""
        if not self.watermark_active:
            return
        
        if self.watermark_canvas_item:
            self.image_canvas.delete(self.watermark_canvas_item)
        
        if not self.watermark_text:
            return
        
        scale_width = self.current_resized_image_size[0] / self.current_image_size[0]
        scale_height = self.current_resized_image_size[1] / self.current_image_size[1]
        scale_factor = (scale_width + scale_height) / 2
        
        display_font_size = max(int(self.font_size * scale_factor), 12)
        
        self.watermark_canvas_item = self.image_canvas.create_text(
            self.watermark_x, self.watermark_y,
            text=self.watermark_text,
            fill=self.watermark_color,
            font=('Arial', display_font_size),
            anchor='center'
        )
    
    def _on_watermark_click(self, event):
        """点击水印区域"""
        if self.watermark_canvas_item:
            bbox = self.image_canvas.bbox(self.watermark_canvas_item)
            if bbox and bbox[0] <= event.x <= bbox[2] and bbox[1] <= event.y <= bbox[3]:
                self.dragging = True
                self.drag_start_x = event.x - self.watermark_x
                self.drag_start_y = event.y - self.watermark_y
    
    def _on_watermark_drag(self, event):
        """拖动水印"""
        if self.dragging:
            self.watermark_x = event.x - self.drag_start_x
            self.watermark_y = event.y - self.drag_start_y
            self._update_watermark_display()
    
    def _on_watermark_release(self, event):
        """释放鼠标"""
        self.dragging = False
    
    def _get_system_font(self, size):
        """获取系统字体，优先支持中文"""
        system = platform.system()
        if system == 'Windows':
            font_paths = [
                'C:/Windows/Fonts/msyh.ttc',
                'C:/Windows/Fonts/simhei.ttf',
                'C:/Windows/Fonts/simsun.ttc',
                'C:/Windows/Fonts/arial.ttf',
                'C:/Windows/Fonts/segoeui.ttf',
            ]
        elif system == 'Darwin':
            font_paths = [
                '/System/Library/Fonts/PingFang.ttc',
                '/System/Library/Fonts/STHeiti Light.ttc',
                '/System/Library/Fonts/Supplemental/Arial Unicode.ttf',
                '/Library/Fonts/Arial.ttf',
                '/System/Library/Fonts/Helvetica.ttc',
                '/Library/Fonts/SF-Pro.ttf',
                '/System/Library/Fonts/SFNS.ttf',
                '/Library/Fonts/HelveticaNeue.ttc',
            ]
        else:
            font_paths = [
                '/usr/share/fonts/truetype/wqy/wqy-microhei.ttc',
                '/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf',
                '/usr/share/fonts/truetype/unifont/unifont.ttf',
                '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
                '/usr/share/fonts/TTF/arial.ttf',
                '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
            ]
        
        for font_path in font_paths:
            try:
                return ImageFont.truetype(font_path, size)
            except (IOError, OSError):
                continue
        
        try:
            return ImageFont.load_default()
        except:
            return None
    
    def _hex_to_rgb(self, hex_color):
        """将十六进制颜色转换为RGB"""
        hex_color = hex_color.lstrip('#')
        if len(hex_color) == 3:
            hex_color = ''.join(c * 2 for c in hex_color)
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def apply_watermark(self):
        """应用水印"""
        self.watermark_text = self.text_input.get().strip()
        if not self.watermark_text:
            messagebox.showinfo(title='Cannot apply!', message='Please enter watermark text.')
            return
        
        orig_x = ((self.watermark_x - self.image_x_co) * self.current_image_size[0]) / self.current_resized_image_size[0]
        orig_y = ((self.watermark_y - self.image_y_co) * self.current_image_size[1]) / self.current_resized_image_size[1]
        
        img_with_watermark = self.image_before_watermark.copy()
        
        original_mode = img_with_watermark.mode
        if original_mode not in ['RGB', 'RGBA']:
            img_with_watermark = img_with_watermark.convert('RGB')
        
        draw = ImageDraw.Draw(img_with_watermark)
        
        font = self._get_system_font(self.font_size)
        
        text_color = self._hex_to_rgb(self.watermark_color)
        
        if font:
            try:
                left, top, right, bottom = draw.textbbox((orig_x, orig_y), self.watermark_text, font=font, anchor='mm')
                text_width = right - left
                text_height = bottom - top
                
                draw_x = orig_x - text_width / 2
                draw_y = orig_y - text_height / 2
                
                draw.text((draw_x, draw_y), self.watermark_text, fill=text_color, font=font)
            except Exception as e:
                print(f"Error drawing text with font: {e}")
                draw.text((orig_x, orig_y), self.watermark_text, fill=text_color, anchor='mm')
        else:
            draw.text((orig_x, orig_y), self.watermark_text, fill=text_color, anchor='mm')
        
        self.parent.image_copy = img_with_watermark
        
        self.parent.image_copy_resized = self.parent.image_copy.resize(
            self.current_resized_image_size, Image.Resampling.LANCZOS
        )
        
        if self.watermark_canvas_item:
            self.image_canvas.delete(self.watermark_canvas_item)
            self.watermark_canvas_item = None
        
        self._deactivate_watermark()
        
        im = ImageTk.PhotoImage(self.parent.image_copy_resized)
        self.parent.show_image(modified=im)
        
        self.parent.save_b.configure(state="normal")
        
        if hasattr(self.parent, 'save_history'):
            self.parent.save_history()
    
    def cancel_watermark(self):
        """取消水印"""
        self._deactivate_watermark()
        self.image_before_watermark = None
    
    def cleanup(self):
        """清理水印状态（用于保存时）"""
        if self.watermark_active:
            self._deactivate_watermark()
    
    def reset(self):
        """重置水印状态"""
        if self.watermark_active:
            if self.watermark_canvas_item:
                self.image_canvas.delete(self.watermark_canvas_item)
                self.watermark_canvas_item = None
            self.image_before_watermark = self.parent.image_copy