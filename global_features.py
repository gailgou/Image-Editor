class HistoryManager:
    """历史记录管理器，用于实现undo/redo功能"""
    
    def __init__(self, max_steps=10):
        """初始化历史记录管理器
        
        Args:
            max_steps: 最大保留的历史步数，默认为10
        """
        self.max_steps = max_steps
        self.history = []
        self.current_index = -1
        self.locked = False
    
    def can_undo(self):
        """检查是否可以撤销
        
        Returns:
            bool: True表示可以撤销，False表示不可撤销
        """
        return self.current_index > 0
    
    def can_redo(self):
        """检查是否可以重做
        
        Returns:
            bool: True表示可以重做，False表示不可重做
        """
        return self.current_index < len(self.history) - 1
    
    def push(self, state):
        """添加新的状态到历史记录
        
        如果在撤销后添加新状态，则清除之后的所有重做历史
        
        Args:
            state: 要保存的状态对象，应该包含图片的完整状态信息
        """
        if self.locked:
            return
        
        # 如果当前索引不是最后一个，清除之后的历史
        if self.current_index < len(self.history) - 1:
            self.history = self.history[:self.current_index + 1]
        
        # 添加新状态
        self.history.append(state)
        
        # 限制历史步数
        if len(self.history) > self.max_steps:
            self.history.pop(0)
        else:
            self.current_index += 1
    
    def undo(self):
        """撤销操作，返回上一个状态
        
        Returns:
            object: 上一个状态，如果无法撤销则返回None
        """
        if not self.can_undo():
            return None
        
        self.current_index -= 1
        return self.history[self.current_index]
    
    def redo(self):
        """重做操作，返回下一个状态
        
        Returns:
            object: 下一个状态，如果无法重做则返回None
        """
        if not self.can_redo():
            return None
        
        self.current_index += 1
        return self.history[self.current_index]
    
    def get_current_state(self):
        """获取当前状态
        
        Returns:
            object: 当前状态，如果历史为空则返回None
        """
        if self.current_index >= 0 and self.current_index < len(self.history):
            return self.history[self.current_index]
        return None
    
    def clear(self):
        """清空历史记录"""
        self.history = []
        self.current_index = -1
    
    def lock(self):
        """锁定历史记录，防止添加新状态（用于undo/redo操作时）"""
        self.locked = True
    
    def unlock(self):
        """解锁历史记录"""
        self.locked = False


class ImageState:
    """图片状态类，用于保存和恢复图片的完整状态"""
    
    def __init__(self, image_copy, image_copy_resized, modified_img, modified_img_resized, 
                 original_image, original_image_resized, mirrored=False):
        """初始化图片状态
        
        Args:
            image_copy: 当前图片副本（未调整大小）
            image_copy_resized: 调整大小后的当前图片副本
            modified_img: 修改后的图片（未调整大小）
            modified_img_resized: 调整大小后的修改后图片
            original_image: 原始图片（未调整大小）
            original_image_resized: 调整大小后的原始图片
            mirrored: 是否镜像翻转
        """
        # 深拷贝图片对象，确保状态独立
        self.image_copy = image_copy.copy() if image_copy else None
        self.image_copy_resized = image_copy_resized.copy() if image_copy_resized else None
        self.modified_img = modified_img.copy() if modified_img else None
        self.modified_img_resized = modified_img_resized.copy() if modified_img_resized else None
        self.original_image = original_image.copy() if original_image else None
        self.original_image_resized = original_image_resized.copy() if original_image_resized else None
        self.mirrored = mirrored


class OriginalImageComparison:
    """原图对比功能类，实现鼠标点击显示原图，松开显示编辑后的图"""
    
    def __init__(self):
        """初始化原图对比功能"""
        self.is_showing_original = False
        self.saved_state = None
    
    def show_original(self, editor):
        """显示原图
        
        Args:
            editor: 图片编辑器实例，需要包含以下属性：
                - original_image_resized: 调整大小后的原始图片
                - image_copy_resized: 调整大小后的当前图片副本
                - show_image: 显示图片的方法
        """
        if self.is_showing_original:
            return
        
        # 保存当前状态
        self.saved_state = {
            'image_copy_resized': editor.image_copy_resized.copy() if editor.image_copy_resized else None,
            'image_copy': editor.image_copy.copy() if editor.image_copy else None
        }
        
        # 显示原图
        editor.image_copy_resized = editor.original_image_resized.copy() if editor.original_image_resized else None
        editor.image_copy = editor.original_image.copy() if editor.original_image else None
        
        # 更新显示
        if editor.original_image_resized:
            from PIL import ImageTk
            im = ImageTk.PhotoImage(editor.image_copy_resized)
            editor.show_image(modified=im)
        
        self.is_showing_original = True
    
    def show_edited(self, editor):
        """显示编辑后的图片
        
        Args:
            editor: 图片编辑器实例
        """
        if not self.is_showing_original or not self.saved_state:
            return
        
        # 恢复保存的状态
        editor.image_copy_resized = self.saved_state['image_copy_resized']
        editor.image_copy = self.saved_state['image_copy']
        
        # 更新显示
        if editor.image_copy_resized:
            from PIL import ImageTk
            im = ImageTk.PhotoImage(editor.image_copy_resized)
            editor.show_image(modified=im)
        
        self.is_showing_original = False
        self.saved_state = None
    
    def toggle(self, editor):
        """切换显示状态（显示原图/编辑后的图）
        
        Args:
            editor: 图片编辑器实例
        """
        if self.is_showing_original:
            self.show_edited(editor)
        else:
            self.show_original(editor)
    
    def is_showing(self):
        """检查是否正在显示原图
        
        Returns:
            bool: True表示正在显示原图，False表示显示编辑后的图
        """
        return self.is_showing_original