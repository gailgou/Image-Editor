import tkinter as tk
from tkinter import colorchooser, messagebox
from PIL import ImageDraw, Image, ImageTk
from config import SliderConfig, UIConfig
from utils import mouse_hover, mouse_not_hover


class DrawTool:
    """涂鸦笔工具类，负责处理绘图功能"""
    
    def __init__(self, parent, image_canvas):
        """
        初始化绘图工具
        
        Args:
            parent: 父窗口
            image_canvas: 图像画布
        """
        self.parent = parent
        self.image_canvas = image_canvas
        
        # 状态变量
        self.draw_active = False
        self.pencil_size = SliderConfig.PENCIL_SIZE_DEFAULT
        self.pencil_color = SliderConfig.PENCIL_COLOR_DEFAULT
        self.lines_drawn = []
        self.image_before_draw = None
        
        # 图像尺寸相关
        self.current_image_size = None
        self.current_resized_image_size = None
        self.image_x_co = None
        self.image_y_co = None
        self.point_x = None
        self.point_y = None
        
        # UI组件
        self.draw_toolbar = None
        self.draw_b = None
        self.pencil_size_scale = None
        self.color_chooser_button = None
        self.draw_cancel = None
        self.draw_save = None
        
        # 相关按钮引用（用于状态控制）
        self.crop_b = None
        self.adjust_b = None
        self.filter_b = None
        
        # 图标引用
        self.checked_icon = None
        self.unchecked_icon = None
        self.color_picker_icon = None
    
    def set_buttons(self, draw_b, crop_b, adjust_b, filter_b):
        """设置相关按钮引用"""
        self.draw_b = draw_b
        self.crop_b = crop_b
        self.adjust_b = adjust_b
        self.filter_b = filter_b
    
    def set_icons(self, checked_icon, unchecked_icon, color_picker_icon):
        """设置图标引用"""
        self.checked_icon = checked_icon
        self.unchecked_icon = unchecked_icon
        self.color_picker_icon = color_picker_icon
    
    def update_image_info(self, image_before_draw, current_image_size, 
                           current_resized_image_size, image_x_co, image_y_co):
        """更新图像信息"""
        self.image_before_draw = image_before_draw
        self.current_image_size = current_image_size
        self.current_resized_image_size = current_resized_image_size
        self.image_x_co = image_x_co
        self.image_y_co = image_y_co
    
    def create_draw_toolbar(self, parent_frame, after_frame):
        """创建绘图工具栏"""
        self.draw_toolbar = tk.Frame(
            parent_frame, 
            background=UIConfig.TOP_TOOLBAR_COLOR, 
            height=60
        )
        self.draw_toolbar.pack_propagate(False)
        
        # 铅笔大小标签
        pencil_size_label = tk.Label(
            self.draw_toolbar, text="Size", 
            font=UIConfig.LABEL_FONT,
            background=UIConfig.TOP_TOOLBAR_COLOR, 
            foreground=UIConfig.BUTTON_TEXT_COLOR
        )
        pencil_size_label.pack(side="left", padx=5)
        
        # 铅笔大小滑杆
        self.pencil_size_scale = tk.Scale(
            self.draw_toolbar, 
            from_=SliderConfig.PENCIL_SIZE_MIN, 
            to=SliderConfig.PENCIL_SIZE_MAX, 
            sliderrelief='flat',
            orient="horizontal", 
            fg=UIConfig.BUTTON_TEXT_COLOR, 
            highlightthickness=0,
            command=self.change_pencil_size, 
            cursor="hand2",
            background=UIConfig.TOP_TOOLBAR_COLOR,
            troughcolor='#73B5FA', 
            activebackground='#1065BF'
        )
        self.pencil_size_scale.pack(side="left", padx=5)
        
        # 颜色选择按钮
        self.color_chooser_button = tk.Button(
            self.draw_toolbar, 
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
        
        # 分隔线
        tk.Frame(self.draw_toolbar, width=2, background="#1a252f").pack(side="left", fill="y", padx=10)
        
        # 取消按钮
        self.draw_cancel = tk.Button(
            self.draw_toolbar, text="Cancel",
            font="Arial 12 bold", cursor="hand2", 
            background="white", foreground="#c0392b", 
            bd=3, command=self.cancel_draw,
            padx=20, pady=8, 
            activebackground="#fadbd8", 
            relief="raised",
            highlightbackground="#c0392b"
        )
        self.draw_cancel.bind("<Enter>", lambda e: mouse_hover(self.draw_cancel, color="#fadbd8"))
        self.draw_cancel.bind("<Leave>", lambda e: mouse_not_hover(self.draw_cancel, color="white"))
        self.draw_cancel.pack(side="left", padx=5)
        
        # 应用按钮
        self.draw_save = tk.Button(
            self.draw_toolbar, text="Apply",
            font="Arial 12 bold", cursor="hand2", 
            background="white", foreground="#2980b9", 
            bd=3, command=self.image_after_draw,
            padx=20, pady=8, 
            activebackground="#d4e6f1", 
            relief="raised",
            highlightbackground="#2980b9"
        )
        self.draw_save.bind("<Enter>", lambda e: mouse_hover(self.draw_save, color="#d4e6f1"))
        self.draw_save.bind("<Leave>", lambda e: mouse_not_hover(self.draw_save, color="white"))
        self.draw_save.pack(side="left", padx=5)
    
    def change_pencil_size(self, size):
        """改变铅笔大小"""
        self.pencil_size = int(size)
    
    def choose_color(self):
        """选择颜色"""
        color = colorchooser.askcolor(initialcolor=SliderConfig.PENCIL_COLOR_DEFAULT)
        if color[0]:
            self.pencil_color = color[1]
    
    def activate_draw(self):
        """激活绘图模式"""
        if not self.draw_active:
            # 准备绘图
            self.image_before_draw = Image.new('RGB', size=self.current_image_size)
            self.image_before_draw.paste(self.parent.image_copy, (0, 0))
            
            self.image_canvas.configure(cursor='pencil')
            self.draw_b.configure(image=self.checked_icon)
            
            self.draw_toolbar.pack(after=self.parent.top_toolbar, fill="x")
            
            # 禁用其他工具按钮
            self.crop_b.configure(state="disabled")
            self.adjust_b.configure(state="disabled")
            self.filter_b.configure(state="disabled")
            
            print("draw activated..")
            self.draw_active = True
        else:
            # 取消绘图
            if self.lines_drawn:
                for line in self.lines_drawn:
                    self.image_canvas.delete(line)
                self.lines_drawn = []
                self.image_before_draw = None
                self.image_before_draw = self.parent.image_copy
            
            self.image_canvas.configure(cursor='arrow')
            self.draw_b.configure(image=self.unchecked_icon)
            print("draw deactivated..")
            self.draw_active = False
            
            self.draw_toolbar.pack_forget()
            
            # 启用其他工具按钮
            self.crop_b.configure(state="normal")
            self.adjust_b.configure(state="normal")
            self.filter_b.configure(state="normal")
    
    def draw(self, event):
        """处理绘图事件"""
        if not self.draw_active:
            return
        
        image_width, image_height = self.current_resized_image_size[0], self.current_resized_image_size[1]
        x_co_1 = self.image_x_co
        x_co_2 = self.image_x_co + image_width
        y_co_1 = self.image_y_co
        y_co_2 = self.image_y_co + image_height
        
        if x_co_2 > self.point_x > x_co_1 and y_co_1 < self.point_y < y_co_2:
            if x_co_2 > event.x > x_co_1 and y_co_1 < event.y < y_co_2:
                # 在画布上绘制线条
                lines = self.image_canvas.create_line(
                    self.point_x, self.point_y, event.x, event.y,
                    fill=self.pencil_color, width=self.pencil_size
                )
                
                # 计算原始图像坐标
                orig_x1 = ((self.point_x - self.image_x_co) * self.current_image_size[0]) / self.current_resized_image_size[0]
                orig_y1 = ((self.point_y - self.image_y_co) * self.current_image_size[1]) / self.current_resized_image_size[1]
                orig_x2 = ((event.x - self.image_x_co) * self.current_image_size[0]) / self.current_resized_image_size[0]
                orig_y2 = ((event.y - self.image_y_co) * self.current_image_size[1]) / self.current_resized_image_size[1]
                
                # 计算缩放比例，确保在原始图像上绘制的线条大小与画布上一致
                scale_width = self.current_image_size[0] / self.current_resized_image_size[0]
                scale_height = self.current_image_size[1] / self.current_resized_image_size[1]
                # 使用平均缩放比例
                scale_factor = (scale_width + scale_height) / 2
                
                # 计算在原始图像上应该使用的线条宽度
                scaled_pencil_size = int(self.pencil_size * scale_factor)
                # 确保最小宽度为1
                if scaled_pencil_size < 1:
                    scaled_pencil_size = 1
                
                # 在原始图像上绘制
                img = ImageDraw.Draw(self.image_before_draw)
                img.line(
                    [(orig_x1, orig_y1), (orig_x2, orig_y2)], 
                    fill=self.pencil_color, 
                    width=scaled_pencil_size
                )
                
                self.lines_drawn.append(lines)
                self.point_x, self.point_y = event.x, event.y
    
    def set_mouse_pos(self, x, y):
        """设置鼠标位置"""
        self.point_x, self.point_y = x, y
    
    def image_after_draw(self):
        """绘图后应用"""
        if self.lines_drawn:
            # 更新图像副本
            self.parent.image_copy = self.image_before_draw.copy()
            
            # 调整大小
            self.parent.image_copy_resized = self.parent.image_copy.resize(
                self.current_resized_image_size, Image.Resampling.LANCZOS
            )
            
            # 清除画布上的线条
            for line in self.lines_drawn:
                self.image_canvas.delete(line)
            self.lines_drawn = []
            
            # 隐藏工具栏
            self.draw_toolbar.pack_forget()
            
            # 恢复状态
            self.image_canvas.configure(cursor='arrow')
            self.draw_b.configure(image=self.unchecked_icon)
            self.draw_active = False
            
            # 启用其他工具按钮
            self.crop_b.configure(state="normal")
            self.adjust_b.configure(state="normal")
            self.filter_b.configure(state="normal")
            
            # 更新显示
            im = ImageTk.PhotoImage(self.parent.image_copy_resized)
            self.parent.show_image(modified=im)
            
            # 启用保存按钮
            self.parent.save_b.configure(state="normal")
            
            # 保存当前状态到历史记录
            if hasattr(self.parent, '_save_current_state'):
                self.parent._save_current_state()
        else:
            messagebox.showinfo(title='Cannot apply!', message='You have not drawn anything on the image.')
    
    def cancel_draw(self):
        """取消绘图"""
        if self.lines_drawn:
            for line in self.lines_drawn:
                self.image_canvas.delete(line)
            self.lines_drawn = []
            self.image_before_draw = None
        
        # 隐藏工具栏
        self.draw_toolbar.pack_forget()
        
        # 恢复状态
        self.image_canvas.configure(cursor='arrow')
        self.draw_b.configure(image=self.unchecked_icon)
        self.draw_active = False
        
        # 启用其他工具按钮
        self.crop_b.configure(state="normal")
        self.adjust_b.configure(state="normal")
        self.filter_b.configure(state="normal")
    
    def cleanup(self):
        """清理绘图状态（用于保存时）"""
        if self.draw_active:
            if self.lines_drawn:
                self.parent.image_copy = self.image_before_draw.copy()
                self.parent.image_copy_resized = self.parent.image_copy.resize(
                    self.current_resized_image_size, Image.Resampling.LANCZOS
                )
            
            for line in self.lines_drawn:
                self.image_canvas.delete(line)
            self.lines_drawn = []
            
            self.draw_toolbar.pack_forget()
            
            self.image_canvas.configure(cursor='arrow')
            self.draw_b.configure(image=self.unchecked_icon)
            self.draw_active = False
            
            self.crop_b.configure(state="normal")
            self.adjust_b.configure(state="normal")
            self.filter_b.configure(state="normal")
    
    def reset(self):
        """重置绘图状态"""
        if self.draw_active:
            for line in self.lines_drawn:
                self.image_canvas.delete(line)
                self.lines_drawn = []
            self.image_before_draw = self.parent.image_copy
