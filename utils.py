from config import UIConfig
import tkinter as tk


def mouse_not_hover(button, color=None):
    """鼠标离开按钮时的回调函数"""
    if not color:
        color = 'black'
    button.configure(bg=color)


def mouse_hover(button, color=None):
    """鼠标悬停在按钮上时的回调函数"""
    if not color:
        color = '#473f3f'
    button.configure(bg=color)


def bind_button_hover(button, hover_color=None, normal_color=None):
    """绑定按钮的悬停效果"""
    if hover_color is None:
        hover_color = UIConfig.BUTTON_HOVER_COLOR
    if normal_color is None:
        normal_color = UIConfig.BUTTON_NORMAL_COLOR
    
    button.bind("<Enter>", lambda e: mouse_hover(button, color=hover_color))
    button.bind("<Leave>", lambda e: mouse_not_hover(button, color=normal_color))


def create_scrollable_frame(parent, **kwargs):
    """创建可滚动的框架"""
    canvas = tk.Canvas(parent, **kwargs)
    scrollbar = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas)

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(
            scrollregion=canvas.bbox("all")
        )
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    return canvas, scrollbar, scrollable_frame
