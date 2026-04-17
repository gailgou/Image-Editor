import tkinter as tk
from PIL import Image, ImageTk
from config import UIConfig
from utils import mouse_hover, mouse_not_hover


class HistoryState:
    """历史状态类，用于保存图像编辑的状态"""
    
    def __init__(self, image_copy, image_copy_resized, 
                 current_image_size, current_resized_image_size,
                 mirrored=False):
        """
        初始化历史状态
        
        Args:
            image_copy: 原始大小的图像副本
            image_copy_resized: 调整大小后的图像副本（用于显示）
            current_image_size: 当前图像尺寸
            current_resized_image_size: 调整后的图像尺寸
            mirrored: 是否镜像翻转
        """
        self.image_copy = image_copy.copy() if image_copy else None
        self.image_copy_resized = image_copy_resized.copy() if image_copy_resized else None
        self.current_image_size = current_image_size
        self.current_resized_image_size = current_resized_image_size
        self.mirrored = mirrored
    
    def restore(self):
        """
        恢复状态
        
        Returns:
            包含状态信息的字典
        """
        return {
            'image_copy': self.image_copy.copy() if self.image_copy else None,
            'image_copy_resized': self.image_copy_resized.copy() if self.image_copy_resized else None,
            'current_image_size': self.current_image_size,
            'current_resized_image_size': self.current_resized_image_size,
            'mirrored': self.mirrored
        }


class HistoryManager:
    """历史管理器，负责处理 undo/redo 功能"""
    
    MAX_HISTORY = 10
    
    def __init__(self):
        """初始化历史管理器"""
        self.history = []
        self.current_index = -1
        self.original_state = None
    
    def save_original_state(self, image_copy, image_copy_resized, 
                             current_image_size, current_resized_image_size,
                             mirrored=False):
        """
        保存原始状态（打开新图片时调用）
        
        Args:
            image_copy: 原始大小的图像副本
            image_copy_resized: 调整大小后的图像副本
            current_image_size: 当前图像尺寸
            current_resized_image_size: 调整后的图像尺寸
            mirrored: 是否镜像翻转
        """
        self.original_state = HistoryState(
            image_copy, image_copy_resized,
            current_image_size, current_resized_image_size,
            mirrored
        )
        self.clear()
    
    def push(self, image_copy, image_copy_resized, 
             current_image_size, current_resized_image_size,
             mirrored=False):
        """
        保存当前状态到历史记录
        
        Args:
            image_copy: 原始大小的图像副本
            image_copy_resized: 调整大小后的图像副本
            current_image_size: 当前图像尺寸
            current_resized_image_size: 调整后的图像尺寸
            mirrored: 是否镜像翻转
        """
        state = HistoryState(
            image_copy, image_copy_resized,
            current_image_size, current_resized_image_size,
            mirrored
        )
        
        if self.current_index < len(self.history) - 1:
            self.history = self.history[:self.current_index + 1]
        
        self.history.append(state)
        
        if len(self.history) > self.MAX_HISTORY:
            self.history.pop(0)
        else:
            self.current_index = len(self.history) - 1
    
    def undo(self):
        """
        撤销上一步操作
        
        Returns:
            如果可以撤销，返回恢复的状态字典；否则返回 None
        """
        if not self.can_undo():
            return None
        
        self.current_index -= 1
        
        if self.current_index < 0:
            if self.original_state:
                return self.original_state.restore()
            return None
        
        return self.history[self.current_index].restore()
    
    def redo(self):
        """
        恢复上一步操作
        
        Returns:
            如果可以恢复，返回恢复的状态字典；否则返回 None
        """
        if not self.can_redo():
            return None
        
        self.current_index += 1
        return self.history[self.current_index].restore()
    
    def can_undo(self):
        """
        检查是否可以撤销
        
        Returns:
            True 可以撤销，False 不可以
        """
        if self.original_state and self.current_index >= 0:
            return True
        return self.current_index > 0
    
    def can_redo(self):
        """
        检查是否可以恢复
        
        Returns:
            True 可以恢复，False 不可以
        """
        return self.current_index < len(self.history) - 1
    
    def clear(self):
        """清空历史记录"""
        self.history = []
        self.current_index = -1
    
    def get_original_state(self):
        """
        获取原始状态
        
        Returns:
            原始状态字典，如果没有则返回 None
        """
        if self.original_state:
            return self.original_state.restore()
        return None


class OriginalCompare:
    """原图对比功能类"""
    
    def __init__(self, parent, image_canvas, history_manager):
        """
        初始化原图对比功能
        
        Args:
            parent: 父窗口
            image_canvas: 图像画布
            history_manager: 历史管理器
        """
        self.parent = parent
        self.image_canvas = image_canvas
        self.history_manager = history_manager
        
        self.is_showing_original = False
        self.temp_state = None
        
        self.compare_button = None
    
    def create_compare_button(self, parent_frame):
        """
        创建原图对比按钮
        
        Args:
            parent_frame: 父框架
            
        Returns:
            创建的按钮
        """
        self.compare_button = tk.Button(
            parent_frame, 
            text="Compare",
            font="lucida 10 bold", 
            foreground=UIConfig.BUTTON_TEXT_COLOR,
            background=UIConfig.BUTTON_NORMAL_COLOR,
            bd=0, 
            cursor="hand2",
            activebackground=UIConfig.BUTTON_HOVER_COLOR,
            padx=10, 
            pady=5
        )
        
        mouse_hover(self.compare_button, color=UIConfig.BUTTON_HOVER_COLOR)
        mouse_not_hover(self.compare_button, color=UIConfig.BUTTON_NORMAL_COLOR)
        
        self.compare_button.bind("<Enter>", lambda e: mouse_hover(self.compare_button, color=UIConfig.BUTTON_HOVER_COLOR))
        self.compare_button.bind("<Leave>", lambda e: mouse_not_hover(self.compare_button, color=UIConfig.BUTTON_NORMAL_COLOR))
        
        self.compare_button.bind("<ButtonPress-1>", self.show_original)
        self.compare_button.bind("<ButtonRelease-1>", self.show_modified)
        
        self.compare_button.pack(side="left", padx=5)
        
        return self.compare_button
    
    def show_original(self, event=None):
        """
        显示原图
        
        Args:
            event: 事件对象
        """
        if self.is_showing_original:
            return
        
        original_state = self.history_manager.get_original_state()
        if not original_state:
            return
        
        self.temp_state = {
            'image_copy': self.parent.image_copy.copy() if self.parent.image_copy else None,
            'image_copy_resized': self.parent.image_copy_resized.copy() if self.parent.image_copy_resized else None,
            'current_image_size': self.parent.current_image_size,
            'current_resized_image_size': self.parent.current_resized_image_size,
            'mirrored': self.parent.mirrored
        }
        
        self.parent.image_copy = original_state['image_copy']
        self.parent.image_copy_resized = original_state['image_copy_resized']
        self.parent.current_image_size = original_state['current_image_size']
        self.parent.current_resized_image_size = original_state['current_resized_image_size']
        self.parent.mirrored = original_state['mirrored']
        
        self._update_display()
        
        self.is_showing_original = True
        
        if self.compare_button:
            self.compare_button.configure(relief="sunken")
    
    def show_modified(self, event=None):
        """
        显示编辑后的图
        
        Args:
            event: 事件对象
        """
        if not self.is_showing_original or not self.temp_state:
            return
        
        self.parent.image_copy = self.temp_state['image_copy']
        self.parent.image_copy_resized = self.temp_state['image_copy_resized']
        self.parent.current_image_size = self.temp_state['current_image_size']
        self.parent.current_resized_image_size = self.temp_state['current_resized_image_size']
        self.parent.mirrored = self.temp_state['mirrored']
        
        self._update_display()
        
        self.is_showing_original = False
        self.temp_state = None
        
        if self.compare_button:
            self.compare_button.configure(relief="raised")
    
    def _update_display(self):
        """更新显示"""
        if self.parent.image_copy_resized:
            im = ImageTk.PhotoImage(self.parent.image_copy_resized)
            self.parent.show_image(modified=im)
    
    def update_button_state(self, has_image):
        """
        更新按钮状态
        
        Args:
            has_image: 是否有图像
        """
        if self.compare_button:
            if has_image:
                self.compare_button.configure(state="normal")
            else:
                self.compare_button.configure(state="disabled")
