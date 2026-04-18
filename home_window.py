import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from config import UIConfig, ImageConfig
from utils import mouse_hover, mouse_not_hover


class HomeWindow(tk.Tk):
    """首页窗口类，提供单图处理和批处理两个入口"""
    
    def __init__(self):
        super().__init__()
        
        self._init_config()
        self._create_ui()
        
        self.mainloop()
    
    def _init_config(self):
        """初始化配置"""
        self.title("图片编辑器")
        self.configure(background="#1a1a2e")
        
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = 800
        window_height = 600
        x_co = int(screen_width / 2 - window_width / 2)
        y_co = int(screen_height / 2 - window_height / 2) - 50
        
        self.geometry(f"{window_width}x{window_height}+{x_co}+{y_co}")
        self.resizable(False, False)
        
        self.single_editor = None
        self.batch_editor = None
    
    def _create_ui(self):
        """创建UI组件"""
        title_frame = tk.Frame(self, background="#1a1a2e")
        title_frame.pack(fill="x", pady=80)
        
        title_label = tk.Label(
            title_frame, 
            text="图片编辑器", 
            font=("Arial", 36, "bold"),
            foreground="white",
            background="#1a1a2e"
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text="Image Editor",
            font=("Arial", 14),
            foreground="#888888",
            background="#1a1a2e"
        )
        subtitle_label.pack(pady=10)
        
        buttons_frame = tk.Frame(self, background="#1a1a2e")
        buttons_frame.pack(fill="both", expand=True, padx=100)
        
        self._create_feature_button(
            buttons_frame,
            "单图处理",
            "打开并编辑单张图片",
            self.open_single_image_editor,
            "#3498db",
            "#2980b9"
        )
        
        tk.Frame(buttons_frame, height=30, background="#1a1a2e").pack()
        
        self._create_feature_button(
            buttons_frame,
            "批处理",
            "同时编辑多张图片（最多5张）",
            self.open_batch_image_editor,
            "#27ae60",
            "#229954"
        )
        
        footer_frame = tk.Frame(self, background="#1a1a2e")
        footer_frame.pack(side="bottom", pady=30)
        
        version_label = tk.Label(
            footer_frame,
            text="v 1.0",
            font=("Arial", 10),
            foreground="#888888",
            background="#1a1a2e"
        )
        version_label.pack()
    
    def _create_feature_button(self, parent, title, description, command, color, hover_color):
        """创建功能按钮"""
        button_frame = tk.Frame(
            parent,
            background=color,
            cursor="hand2"
        )
        button_frame.pack(fill="x", ipady=20)
        
        button_frame.bind("<Enter>", lambda e: mouse_hover(button_frame, color=hover_color))
        button_frame.bind("<Leave>", lambda e: mouse_not_hover(button_frame, color=color))
        button_frame.bind("<Button-1>", lambda e: command())
        
        title_label = tk.Label(
            button_frame,
            text=title,
            font=("Arial", 18, "bold"),
            foreground="white",
            background=color
        )
        title_label.pack(pady=(10, 5))
        
        desc_label = tk.Label(
            button_frame,
            text=description,
            font=("Arial", 12),
            foreground="#ecf0f1",
            background=color
        )
        desc_label.pack(pady=(0, 10))
        
        for widget in [title_label, desc_label]:
            widget.bind("<Enter>", lambda e: mouse_hover(button_frame, color=hover_color))
            widget.bind("<Leave>", lambda e: mouse_not_hover(button_frame, color=color))
            widget.bind("<Button-1>", lambda e: command())
    
    def open_single_image_editor(self):
        """打开单图处理编辑器"""
        self.withdraw()
        
        from main import ImageEditor
        
        def on_editor_close():
            self.deiconify()
        
        self.single_editor = ImageEditor()
        self.single_editor.protocol("WM_DELETE_WINDOW", on_editor_close)
    
    def open_batch_image_editor(self):
        """打开批处理编辑器"""
        self.withdraw()
        
        from batch_editor import BatchImageEditor
        
        def on_editor_close():
            self.deiconify()
        
        self.batch_editor = BatchImageEditor()
        self.batch_editor.protocol("WM_DELETE_WINDOW", on_editor_close)
