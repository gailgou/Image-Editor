import tkinter as tk
from tkinter import messagebox
from PIL import ImageTk
from config import UIConfig
from utils import mouse_hover, mouse_not_hover
from image_processor import ImageTransformation


class CropTool:
    """裁剪工具类，负责处理裁剪功能"""
    
    def __init__(self, parent, image_canvas):
        """
        初始化裁剪工具
        
        Args:
            parent: 父窗口
            image_canvas: 图像画布
        """
        self.parent = parent
        self.image_canvas = image_canvas
        
        # 状态变量
        self.crop_active = False
        self.rect = None
        self.rectangles = []
        self.point_x = None
        self.point_y = None
        self.event_x = None
        self.event_y = None
        
        # 图像尺寸相关
        self.current_image_size = None
        self.current_resized_image_size = None
        self.image_x_co = None
        self.image_y_co = None
        
        # UI组件
        self.crop_b = None
        self.crop_save = None
        
        # 相关按钮引用（用于状态控制）
        self.draw_b = None
        self.adjust_b = None
        self.filter_b = None
        
        # 图标引用
        self.checked_icon = None
        self.unchecked_icon = None
        self.save_icon = None
        
        # 图像处理器
        self.image_transformation = ImageTransformation()
    
    def set_buttons(self, crop_b, crop_save, draw_b, adjust_b, filter_b):
        """设置相关按钮引用"""
        self.crop_b = crop_b
        self.crop_save = crop_save
        self.draw_b = draw_b
        self.adjust_b = adjust_b
        self.filter_b = filter_b
    
    def set_icons(self, checked_icon, unchecked_icon, save_icon):
        """设置图标引用"""
        self.checked_icon = checked_icon
        self.unchecked_icon = unchecked_icon
        self.save_icon = save_icon
    
    def update_image_info(self, current_image_size, current_resized_image_size, 
                          image_x_co, image_y_co):
        """更新图像信息"""
        self.current_image_size = current_image_size
        self.current_resized_image_size = current_resized_image_size
        self.image_x_co = image_x_co
        self.image_y_co = image_y_co
    
    def activate_crop(self):
        """激活裁剪模式"""
        # 如果绘图模式激活，先取消
        if self.parent.draw_tool and self.parent.draw_tool.draw_active:
            self.parent.draw_tool.activate_draw()
        
        if not self.crop_active:
            self.crop_b.configure(image=self.checked_icon)
            self.image_canvas.configure(cursor='plus')
            self.crop_active = True
            
            # 禁用其他工具按钮
            self.draw_b.configure(state="disabled")
            self.adjust_b.configure(state="disabled")
            self.filter_b.configure(state="disabled")
        else:
            self.image_canvas.configure(cursor='arrow')
            self.crop_b.configure(image=self.unchecked_icon)
            self.crop_save.pack_forget()
            if self.rect:
                self.image_canvas.delete(self.rect)
            
            self.crop_active = False
            
            # 启用其他工具按钮
            self.draw_b.configure(state="normal")
            self.adjust_b.configure(state="normal")
            self.filter_b.configure(state="normal")
    
    def start_crop(self, event):
        """开始裁剪（鼠标按下事件）"""
        if not self.crop_active:
            return
        
        if self.rect:
            self.rectangles = []
            self.image_canvas.delete(self.rect)
        
        self.rect = self.image_canvas.create_rectangle(0, 0, 0, 0, outline="black", width=3)
        self.point_x, self.point_y = event.x, event.y
    
    def draw_crop_rect(self, event):
        """绘制裁剪矩形（鼠标拖动事件）"""
        if not self.crop_active:
            return
        
        if not self.rectangles:
            self.rectangles.append(self.rect)
        
        image_width, image_height = self.current_resized_image_size[0], self.current_resized_image_size[1]
        x_co_1 = self.image_x_co
        x_co_2 = self.image_x_co + image_width
        y_co_1 = self.image_y_co
        y_co_2 = self.image_y_co + image_height
        
        if x_co_2 > event.x > x_co_1 and y_co_1 + 2 < event.y < y_co_2:
            self.image_canvas.coords(self.rect, self.point_x, self.point_y, event.x, event.y)
            
            self.event_x, self.event_y = event.x, event.y
    
    def end_crop(self, event):
        """结束裁剪（鼠标释放事件）"""
        if self.crop_active:
            self.crop_save.pack(side="left", padx=10, in_=self.parent.center_toolbar)
    
    def crop_image(self):
        """执行裁剪"""
        if self.rectangles:
            # 计算原始图像坐标
            orig_x1 = ((self.point_x - self.image_x_co) * self.current_image_size[0]) / self.current_resized_image_size[0]
            orig_y1 = ((self.point_y - self.image_y_co) * self.current_image_size[1]) / self.current_resized_image_size[1]
            orig_x2 = ((self.event_x - self.image_x_co) * self.current_image_size[0]) / self.current_resized_image_size[0]
            orig_y2 = ((self.event_y - self.image_y_co) * self.current_image_size[1]) / self.current_resized_image_size[1]
            
            # 裁剪原始图像
            self.parent.image_copy = self.image_transformation.crop(
                self.parent.image_copy, (int(orig_x1), int(orig_y1), int(orig_x2), int(orig_y2))
            )
            
            # 裁剪调整大小的图像
            self.parent.image_copy_resized = self.image_transformation.crop(
                self.parent.image_copy_resized, (
                    int(self.point_x - self.image_x_co),
                    int(self.point_y - self.image_y_co),
                    int(self.event_x - self.image_x_co),
                    int(self.event_y - self.image_y_co)
                )
            )
            
            # 更新图像尺寸
            self.current_image_size = self.parent.image_copy.size
            self.current_resized_image_size = self.parent.image_copy_resized.size
            
            # 清理
            self.image_canvas.delete(self.rect)
            self.rect = None
            self.rectangles = []
            
            self.crop_save.pack_forget()
            
            # 更新显示
            im = ImageTk.PhotoImage(self.parent.image_copy_resized)
            self.parent.show_image(modified=im)
            
            # 启用保存按钮
            self.parent.save_b.configure(state="normal")
            
            # 保存当前状态到历史记录
            if hasattr(self.parent, '_save_current_state'):
                self.parent._save_current_state()
            
            # 恢复状态
            self.crop_b.configure(image=self.unchecked_icon)
            self.image_canvas.configure(cursor='arrow')
            self.crop_active = False
            
            # 启用其他工具按钮
            self.draw_b.configure(state="normal")
            self.adjust_b.configure(state="normal")
            self.filter_b.configure(state="normal")
        else:
            messagebox.showinfo(
                title="Can't crop !", 
                message="Please select the portion of the image you want to crop"
            )
    
    def cleanup(self):
        """清理裁剪状态（用于保存时）"""
        if self.crop_active:
            self.image_canvas.delete(self.rect)
            self.activate_crop()
    
    def reset(self):
        """重置裁剪状态"""
        if self.crop_active:
            self.image_canvas.delete(self.rect)
            self.crop_save.pack_forget()
            self.crop_active = False
            self.crop_b.configure(image=self.unchecked_icon)
            self.image_canvas.configure(cursor='arrow')
