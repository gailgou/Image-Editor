import time
import tkinter as tk
from tkinter import colorchooser
from tkinter import messagebox
from tkinter import filedialog
from PIL import ImageTk, Image
import PIL
from PIL import ImageDraw
import os

from config import UIConfig, ImageConfig, SliderConfig, WindowConfig
from utils import mouse_hover, mouse_not_hover
from ui_components import Adjustments, Filters
from image_processor import ImageTransformation, ImageComparison, ImageResizer
from draw_tool import DrawTool
from crop_tool import CropTool
from global_features import HistoryManager, ImageState, OriginalImageComparison


class ImageEditor(tk.Tk):
    """图片编辑器主窗口类"""
    
    def __init__(self):
        super().__init__()
        
        self._init_config()
        self._init_image_state()
        self._init_ui_state()
        self._init_processors()
        
        self._create_splash_screen()
        self._create_main_window()
        
        self.show_splash_screen()
        self.mainloop()
    
    def _init_config(self):
        """初始化配置"""
        self.button_background = 'grey'
        self.max_height = ImageConfig.MAX_HEIGHT
        self.max_width = ImageConfig.MAX_WIDTH
        self.degree = ImageConfig.ROTATE_DEGREE
        self.delay = ImageConfig.SPLASH_SCREEN_DELAY
    
    def _init_image_state(self):
        """初始化图像状态"""
        self.original_image_resized = None
        self.image_copy_resized = None
        self.modified_img_resized = None
        self.image_before_draw = None
        self.original_image = None
        self.modified_img = None
        self.image_copy = None
        self.current_image_size = None
        self.current_resized_image_size = None
        self.original_hash = None
        self.img2 = None
        self.start_time = time.time()
        self.error = None
        
        self.image_paths = []
        self.current_index = None
        self.mirrored = False
    
    def _init_ui_state(self):
        """初始化UI状态"""
        self.x = 8
        self.loading_label = None
    
    def _init_processors(self):
        """初始化处理器"""
        self.image_transformation = ImageTransformation()
        self.image_comparison = ImageComparison()
        self.image_resizer = ImageResizer()
        
        # 初始化全局功能
        self.history_manager = HistoryManager(max_steps=10)
        self.original_comparison = OriginalImageComparison()
        
        # 绘图和裁剪工具将在创建画布后初始化
        self.draw_tool = None
        self.crop_tool = None
    
    def _create_splash_screen(self):
        """创建启动画面"""
        self.wm_overrideredirect(1)
        self.configure(background="black")
        
        window_width, window_height = ImageConfig.SPLASH_SCREEN_WIDTH, ImageConfig.SPLASH_SCREEN_HEIGHT
        screen_width, screen_height = self.winfo_screenwidth(), self.winfo_screenheight()
        x_co = int(screen_width / 2 - window_width / 2)
        y_co = int(screen_height / 2 - window_height / 2) - 50
        
        self.geometry(f"{window_width}x{window_height}+{x_co}+{y_co}")
        
        self.splash_frame = tk.Frame(self, background="black")
        self.splash_frame.pack(fill="both", expand=True)
        
        self.image_editor_window = tk.Frame(self)
        
        wallpaper = Image.open('images_ie/splash_screen_ie.jpg')
        wallpaper = wallpaper.resize((window_width, window_height - 30), Image.Resampling.LANCZOS)
        wallpaper = ImageTk.PhotoImage(wallpaper)
        
        self.loading = Image.open('images_ie/loader_ie.png')
        self.loading = self.loading.resize((19, 19), Image.Resampling.LANCZOS)
        self.loading = ImageTk.PhotoImage(self.loading)
        
        self.wallpaper_label = tk.Label(self, image=wallpaper, bd=0)
        self.wallpaper_label.place(x=0, y=0)
        
        self.developer_label = tk.Label(
            self, text='Developed by Ritik', 
            foreground="white", font="lucida 10 bold", 
            background='#1e2329'
        )
        self.developer_label.place(x=350, y=260)
    
    def _create_main_window(self):
        """创建主窗口"""
        self._load_icons()
        self._create_toolbars()
        
        # 在创建画布后初始化绘图和裁剪工具
        self.draw_tool = DrawTool(self, self.image_canvas)
        self.crop_tool = CropTool(self, self.image_canvas)
        
        self._create_buttons()
        
        # 为工具设置按钮和图标引用
        self._setup_tools()
        
        # 创建绘图工具栏
        self._create_draw_toolbar()
    
    def _create_toolbars(self):
        """创建工具栏"""
        self.top_toolbar = tk.Frame(
            self.image_editor_window, 
            background=UIConfig.TOP_TOOLBAR_COLOR, 
            height=50
        )
        self.top_toolbar.pack(fill="x")
        self.top_toolbar.pack_propagate(False)
        
        self.left_toolbar = tk.Frame(
            self.top_toolbar, 
            background=UIConfig.TOP_TOOLBAR_COLOR
        )
        self.left_toolbar.pack(side="left", padx=10)
        
        self.center_toolbar = tk.Frame(
            self.top_toolbar, 
            background=UIConfig.TOP_TOOLBAR_COLOR
        )
        self.center_toolbar.pack(side="left", padx=20, expand=True)
        
        self.right_toolbar = tk.Frame(
            self.top_toolbar, 
            background=UIConfig.TOP_TOOLBAR_COLOR
        )
        self.right_toolbar.pack(side="right", padx=10)
        
        self.image_canvas = tk.Canvas(
            self.image_editor_window, 
            bd=0, 
            highlightbackground="black", 
            background=UIConfig.CANVAS_BACKGROUND
        )
        self.image_canvas.bind('<B1-Motion>', self._on_mouse_drag)
        self.image_canvas.bind('<ButtonPress-1>', self._on_mouse_press)
        self.image_canvas.bind('<ButtonRelease-1>', self._on_mouse_release)
        # 原图对比功能的鼠标事件绑定
        self.image_canvas.bind('<ButtonPress-2>', self.start_comparison)  # 右键点击
        self.image_canvas.bind('<ButtonRelease-2>', self.end_comparison)  # 右键释放
        self.image_canvas.pack(fill="both", expand=True)
        
        self.bottom_toolbar = tk.Frame(
            self.image_editor_window, 
            background=UIConfig.BOTTOM_TOOLBAR_COLOR, 
            height=50
        )
        self.bottom_toolbar.pack(fill="x", side="bottom")
        self.bottom_toolbar.pack_propagate(False)
        self.bottom_toolbar.winfo_toplevel().attributes('-alpha', 0.9)
        
        self.bottom_left = tk.Frame(
            self.bottom_toolbar, 
            background=UIConfig.BOTTOM_TOOLBAR_COLOR
        )
        self.bottom_left.pack(side="left", padx=10)
        
        self.bottom_center = tk.Frame(
            self.bottom_toolbar, 
            background=UIConfig.BOTTOM_TOOLBAR_COLOR
        )
        self.bottom_center.pack(side="left", padx=20, expand=True)
        
        self.bottom_right = tk.Frame(
            self.bottom_toolbar, 
            background=UIConfig.BOTTOM_TOOLBAR_COLOR
        )
        self.bottom_right.pack(side="right", padx=10)
    
    def _load_icons(self):
        """加载图标"""
        self.flip_icon = self._load_icon('images_ie/flip2_ie.png')
        self.rotate_icon = self._load_icon('images_ie/rotate_ie.png')
        self.next_icon = self._load_icon('images_ie/right_ie.png')
        self.previous_icon = self._load_icon('images_ie/left_ie.png')
        self.adjust_icon = self._load_icon('images_ie/adjust_ie.png')
        self.filter_icon = self._load_icon('images_ie/filter_ie.png')
        self.save_icon = self._load_icon('images_ie/save_ie.png')
        self.delete_icon = self._load_icon('images_ie/delete_ie.png')
        self.power_off_icon = self._load_icon('images_ie/power-button_ie.png')
        self.reset_icon = self._load_icon('images_ie/reset_ie.png')
        self.color_picker_icon = self._load_icon('images_ie/color_picker_ie.png')
        
        self.error_icon = self._load_icon('images_ie/error_ie.png', size=(50, 50))
        self.open_image_icon = self._load_icon('images_ie/open_image_ie.png', size=(150, 120))
        self.open_image_small_icon = self._load_icon('images_ie/open_image_ie.png', size=(50, 40))
        self.checked_icon = self._load_icon('images_ie/checked_ie.png')
        self.unchecked_icon = self._load_icon('images_ie/unchecked_ie.png')
    
    def _load_icon(self, path, size=(25, 25)):
        """加载单个图标"""
        icon = Image.open(path)
        icon = icon.resize(size, Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(icon)
    
    def _create_buttons(self):
        """创建按钮"""
        # 左侧工具栏按钮
        self.open_image_button = self._create_toolbar_button(
            self.left_toolbar, "Open", self.open_image_small_icon,
            self.open_image
        )
        
        self.save_b = self._create_toolbar_button(
            self.left_toolbar, "Save", self.save_icon,
            self.save, state='disabled'
        )
        
        self.reset_b = self._create_toolbar_button(
            self.left_toolbar, "Reset", self.reset_icon,
            self.reset
        )
        
        # 分隔线
        tk.Frame(self.left_toolbar, width=2, background="#1a252f").pack(side="left", fill="y", padx=10)
        
        # 中间工具栏按钮
        self.adjust_b = self._create_toolbar_button(
            self.center_toolbar, "Adjust", self.adjust_icon,
            self.open_adjustment_window
        )
        
        self.filter_b = self._create_toolbar_button(
            self.center_toolbar, "Filters", self.filter_icon,
            self.open_filter_window
        )
        
        self.draw_b = self._create_toolbar_button(
            self.center_toolbar, "Draw", self.unchecked_icon,
            self.activate_draw
        )
        
        self.crop_b = self._create_toolbar_button(
            self.center_toolbar, "Crop", self.unchecked_icon,
            self.activate_crop
        )
        
        # 分隔线
        tk.Frame(self.center_toolbar, width=2, background="#1a252f").pack(side="left", fill="y", padx=10)
        
        # 旋转和翻转按钮
        rotate_b = self._create_toolbar_button(
            self.center_toolbar, "Rotate", self.rotate_icon,
            self.rotate
        )
        
        flip_b = self._create_toolbar_button(
            self.center_toolbar, "Flip", self.flip_icon,
            self.mirror
        )
        
        # 裁剪应用按钮
        self.crop_save = self._create_toolbar_button(
            self.image_editor_window, "Apply Crop", self.save_icon,
            self.crop_image,
            bg="#27ae60", hover_bg="#229954"
        )
        
        # 底部工具栏按钮
        previous_b = self._create_toolbar_button(
            self.bottom_center, "Previous", self.previous_icon,
            self.previous_image
        )
        
        self.delete_b = self._create_toolbar_button(
            self.bottom_center, "Delete", self.delete_icon,
            self.delete, state="disable"
        )
        
        next_b = self._create_toolbar_button(
            self.bottom_center, "Next", self.next_icon,
            self.next_image
        )
        
        # 右侧工具栏按钮
        # 撤销和重做按钮
        self.undo_b = self._create_toolbar_button(
            self.right_toolbar, "Undo", self.previous_icon,
            self.undo, state='disabled'
        )
        
        self.redo_b = self._create_toolbar_button(
            self.right_toolbar, "Redo", self.next_icon,
            self.redo, state='disabled'
        )
        
        # 原图对比按钮
        self.compare_b = self._create_toolbar_button(
            self.right_toolbar, "Compare", self.reset_icon,
            self.toggle_comparison
        )
        
        # 分隔线
        tk.Frame(self.right_toolbar, width=2, background="#1a252f").pack(side="left", fill="y", padx=10)
        
        exit_window = self._create_toolbar_button(
            self.right_toolbar, "Exit", self.power_off_icon,
            self.exit_window,
            bg="#e74c3c", hover_bg="#c0392b"
        )
        
        # 标签
        version_label = tk.Label(
            self.bottom_left, text="v 1.0", 
            background=UIConfig.BOTTOM_TOOLBAR_COLOR,
            foreground="#bdc3c7", 
            font="lucida 9 bold"
        )
        version_label.pack(side="left")
        
        self.status_bar = tk.Label(
            self.bottom_right, 
            background=UIConfig.BOTTOM_TOOLBAR_COLOR,
            foreground="#ecf0f1", 
            font="lucida 10 bold"
        )
        self.status_bar.pack(side="right")
        
        # 错误按钮
        self.error_b = tk.Button(
            self.image_editor_window, 
            text="It appears that we don't support this file format.",
            image=self.error_icon, 
            compound="left", 
            font="lucida 11 bold",
            background=UIConfig.BUTTON_NORMAL_COLOR, 
            foreground=UIConfig.BUTTON_TEXT_COLOR, 
            bd=0, 
            padx=5
        )
    
    def _create_toolbar_button(self, parent, text, icon, command, 
                                 state='normal', 
                                 bg=UIConfig.BUTTON_NORMAL_COLOR,
                                 hover_bg=UIConfig.BUTTON_HOVER_COLOR):
        """创建工具栏按钮"""
        button = tk.Button(
            parent, text=text, font="lucida 10 bold",
            image=icon, compound="left",
            foreground=UIConfig.BUTTON_TEXT_COLOR,
            background=bg, bd=0, cursor="hand2",
            activebackground=hover_bg, command=command,
            padx=10, pady=5, state=state
        )
        
        mouse_hover(button, color=hover_bg)
        mouse_not_hover(button, color=bg)
        
        button.bind("<Enter>", lambda e: mouse_hover(button, color=hover_bg))
        button.bind("<Leave>", lambda e: mouse_not_hover(button, color=bg))
        button.pack(side="left", padx=5)
        
        return button
    
    def _create_draw_toolbar(self):
        """创建绘图工具栏 - 委托给draw_tool"""
        # 为draw_tool设置图标引用
        self.draw_tool.set_icons(
            self.checked_icon, 
            self.unchecked_icon, 
            self.color_picker_icon
        )
        
        # 创建绘图工具栏
        self.draw_tool.create_draw_toolbar(self.image_editor_window, self.top_toolbar)
    
    def _setup_tools(self):
        """设置工具的按钮引用"""
        # 设置绘图工具的按钮引用
        self.draw_tool.set_buttons(
            self.draw_b, 
            self.crop_b, 
            self.adjust_b, 
            self.filter_b
        )
        
        # 设置裁剪工具的按钮引用
        self.crop_tool.set_buttons(
            self.crop_b, 
            self.crop_save, 
            self.draw_b, 
            self.adjust_b, 
            self.filter_b
        )
        
        # 设置裁剪工具的图标引用
        self.crop_tool.set_icons(
            self.checked_icon, 
            self.unchecked_icon, 
            self.save_icon
        )
    
    def _update_tools_image_info(self):
        """更新工具的图像信息"""
        # 更新绘图工具的图像信息
        self.draw_tool.update_image_info(
            self.image_before_draw,
            self.current_image_size,
            self.current_resized_image_size,
            self.image_x_co,
            self.image_y_co
        )
        
        # 更新裁剪工具的图像信息
        self.crop_tool.update_image_info(
            self.current_image_size,
            self.current_resized_image_size,
            self.image_x_co,
            self.image_y_co
        )
    
    # 鼠标事件处理
    def _on_mouse_press(self, event):
        """鼠标按下事件"""
        # 委托给裁剪工具
        self.crop_tool.start_crop(event)
        
        # 委托给绘图工具
        self.draw_tool.set_mouse_pos(event.x, event.y)
    
    def _on_mouse_drag(self, event):
        """鼠标拖动事件"""
        # 委托给裁剪工具
        self.crop_tool.draw_crop_rect(event)
        
        # 委托给绘图工具
        self.draw_tool.draw(event)
    
    def _on_mouse_release(self, event):
        """鼠标释放事件"""
        # 委托给裁剪工具
        self.crop_tool.end_crop(event)
    
    # 以下是原有方法的重构
    def show_splash_screen(self):
        """显示启动画面"""
        self.loading_label = tk.Label(self.splash_frame, image=self.loading, bd=0)
        self.loading_label.place(x=self.x, y=294)
        self.x += 22
        if self.x != 470:
            self.after(self.delay, self.show_splash_screen)
        else:
            self.developer_label.destroy()
            self.splash_frame.destroy()
            self.loading_label.destroy()
            self.wallpaper_label.destroy()
            self.wm_overrideredirect(0)
            
            self.image_editor_window.pack(fill="both", expand=True)
            self.wm_attributes('-fullscreen', True)
    
    def open_image(self):
        """打开图像"""
        file_object = filedialog.askopenfile(
            filetypes=(('jpg', '*.jpg'), ('png', '*.png'), ('jpeg', '*.jpeg'))
        )
        if file_object:
            self.delete_b.configure(state="normal")
            
            filename = file_object.name
            directory = filename.replace(os.path.basename(filename), "")
            files_list = os.listdir(directory)
            
            self.image_paths = []
            for file in files_list:
                for fmt in ImageConfig.SUPPORTED_FORMATS:
                    if f'.{fmt}' in file or f'.{fmt.lower()}' in file.lower():
                        self.image_paths.append(os.path.join(directory, file))
                        break
            
            for i, image in enumerate(self.image_paths):
                if image == filename:
                    self.current_index = i
            self.show_image(image=self.image_paths[self.current_index])
    
    def resize_image(self, image):
        """调整图像大小"""
        image.thumbnail((self.max_width, self.max_height))
        
        self.original_hash = self.image_comparison.get_image_hash(image)
        
        self.current_resized_image_size = (image.size[0], image.size[1])
        return image
    
    def photo_image_object(self, image):
        """创建PhotoImage对象"""
        self.original_image = Image.open(image)
        self.current_image_size = self.original_image.size
        self.modified_img = self.original_image
        self.image_copy = self.original_image
        
        self.original_image_resized = Image.open(image)
        
        self.modified_img_resized = self.original_image_resized
        self.image_copy_resized = self.original_image_resized
        
        im = self.resize_image(self.original_image_resized)
        im = ImageTk.PhotoImage(im)
        return im
    
    def show_image(self, image=None, modified=None):
        """显示图像"""
        self.status_bar.configure(text=f"Image  :  {self.current_index + 1}  of  {len(self.image_paths)}")
        if self.error:
            self.error_b.place_forget()
            self.error = None
        
        im = None
        if image:
            try:
                im = self.photo_image_object(image)
            except:
                self.image_copy = self.modified_img = self.original_image_resized = self.original_image = None
                self.image_canvas.image = ''
                self.error_b.place(x=600, y=380)
                self.error = True
                return
        
        elif modified:
            im = modified
        
        canvas_width = self.image_canvas.winfo_width()
        canvas_height = self.image_canvas.winfo_height()
        
        if canvas_width <= 1:
            canvas_width = self.winfo_screenwidth()
        if canvas_height <= 1:
            canvas_height = self.winfo_screenheight() - 100
        
        image_width, image_height = self.current_resized_image_size[0], self.current_resized_image_size[1]
        self.image_x_co = (canvas_width / 2) - image_width / 2
        self.image_y_co = (canvas_height / 2) - image_height / 2
        self.image_canvas.image = im
        
        # 更新工具的图像信息
        self._update_tools_image_info()
        
        if image_height < canvas_height:
            self.image_canvas.create_image(self.image_x_co, self.image_y_co, image=im, anchor="nw")
        else:
            self.image_canvas.create_image(self.image_x_co, 0, image=im, anchor="nw")
    
    def previous_image(self):
        """上一张图像"""
        if self.image_paths:
            self.save_b.configure(state="disable")
            
            if self.current_index != 0:
                self.current_index -= 1
            self.show_image(image=self.image_paths[self.current_index])
            
            self.delete_b.configure(state="normal")
    
    def next_image(self):
        """下一张图像"""
        if self.image_paths:
            self.save_b.configure(state="disable")
            
            if self.current_index != len(self.image_paths) - 1:
                self.current_index += 1
            self.show_image(image=self.image_paths[self.current_index])
            
            self.delete_b.configure(state="normal")
    
    def rotate(self):
        """旋转图像"""
        if self.original_image and not self.error:
            self.modified_img_resized = self.image_transformation.rotate(
                self.image_copy_resized, self.degree
            )
            self.image_copy_resized = self.modified_img_resized
            
            self.modified_img = self.image_transformation.rotate(
                self.image_copy, self.degree
            )
            
            self.image_copy = self.modified_img
            self.image_copy_resized = self.modified_img_resized
            
            self.compare_images()
            
            self.current_resized_image_size = self.modified_img_resized.size
            
            # 保存当前状态到历史记录
            self._save_current_state()
            
            im = ImageTk.PhotoImage(self.modified_img_resized)
            self.show_image(modified=im)
    
    def mirror(self):
        """镜像翻转"""
        if self.original_image and not self.error:
            if not self.mirrored:
                self.modified_img = self.image_transformation.mirror(self.image_copy)
                self.modified_img_resized = self.image_transformation.mirror(self.image_copy_resized)
                self.mirrored = True
            else:
                self.modified_img = self.image_transformation.mirror(self.modified_img)
                self.modified_img_resized = self.image_transformation.mirror(self.modified_img_resized)
                self.mirrored = False
            
            self.image_copy = self.modified_img
            self.image_copy_resized = self.modified_img_resized
            
            self.compare_images()
            
            # 保存当前状态到历史记录
            self._save_current_state()
            
            im = ImageTk.PhotoImage(self.modified_img_resized)
            self.show_image(modified=im)
    
    # 委托给工具类的方法
    def activate_draw(self):
        """激活绘图模式 - 委托给draw_tool"""
        if self.original_image and not self.error:
            # 确保图像信息已更新
            self._update_tools_image_info()
            self.draw_tool.activate_draw()
    
    def activate_crop(self):
        """激活裁剪模式 - 委托给crop_tool"""
        if self.original_image and not self.error:
            # 确保图像信息已更新
            self._update_tools_image_info()
            self.crop_tool.activate_crop()
    
    def crop_image(self):
        """裁剪图像 - 委托给crop_tool"""
        self.crop_tool.crop_image()
    
    def image_after_draw(self):
        """绘图后应用 - 委托给draw_tool"""
        self.draw_tool.image_after_draw()
    
    def cancel_draw(self):
        """取消绘图 - 委托给draw_tool"""
        self.draw_tool.cancel_draw()
    
    def change_pencil_size(self, size):
        """改变铅笔大小 - 委托给draw_tool"""
        self.draw_tool.change_pencil_size(size)
    
    def choose_color(self):
        """选择颜色 - 委托给draw_tool"""
        self.draw_tool.choose_color()
    
    def save(self):
        """保存图像"""
        image_path_object = filedialog.asksaveasfile(defaultextension='.jpg')
        
        if image_path_object:
            image_path = image_path_object.name
            
            # 清理绘图状态
            if self.draw_tool and self.draw_tool.draw_active:
                self.draw_tool.cleanup()
            
            # 清理裁剪状态
            if self.crop_tool and self.crop_tool.crop_active:
                self.crop_tool.cleanup()
            
            self.image_copy.save(image_path)
            self.image_paths.insert(self.current_index + 1, image_path)
            self.current_index += 1
            self.show_image(image=image_path)
        
        self.delete_b.configure(state="normal")
        self.save_b.configure(state="disable")
    
    def reset(self):
        """重置图像"""
        if self.original_image and not self.error:
            if self.draw_tool and self.draw_tool.draw_active:
                self.draw_tool.reset()
            elif self.crop_tool and self.crop_tool.crop_active:
                self.crop_tool.reset()
            else:
                current_original_image = self.image_paths[self.current_index]
                self.show_image(image=current_original_image)
            
            self.delete_b.configure(state="normal")
            self.save_b.configure(state="disable")
    
    def open_adjustment_window(self):
        """打开调整窗口"""
        if self.original_image and not self.error:
            self.delete_b.configure(state="disable")
            Adjustments(
                self, self.image_copy, self.modified_img, 
                self.image_copy_resized, self.modified_img_resized
            )
    
    def open_filter_window(self):
        """打开滤镜窗口"""
        if self.original_image and not self.error:
            self.delete_b.configure(state="disable")
            Filters(
                self, self.image_copy, self.modified_img, 
                self.image_copy_resized, self.modified_img_resized
            )
    
    def delete(self):
        """删除图像"""
        if self.image_paths:
            self.original_image.close()
            os.remove(self.image_paths[self.current_index])
            
            if len(self.image_paths) - 1 == self.current_index:
                self.image_paths.remove(self.image_paths[self.current_index])
                self.current_index = 0
            else:
                self.image_paths.remove(self.image_paths[self.current_index])
            
            if self.image_paths:
                self.show_image(image=self.image_paths[self.current_index])
            else:
                self.status_bar.configure(text="")
                self.image_canvas.image = ''
                
                if self.error:
                    self.error_b.place_forget()
                    self.error = None
    
    def compare_images(self):
        """比较图像"""
        if self.original_hash != self.image_comparison.get_image_hash(self.image_copy_resized):
            self.save_b.configure(state="normal")
        else:
            self.save_b.configure(state='disable')
    
    # 全局功能相关方法
    def _save_current_state(self):
        """保存当前图片状态到历史记录"""
        if self.original_image is None or self.error:
            return
        
        state = ImageState(
            image_copy=self.image_copy,
            image_copy_resized=self.image_copy_resized,
            modified_img=self.modified_img,
            modified_img_resized=self.modified_img_resized,
            original_image=self.original_image,
            original_image_resized=self.original_image_resized,
            mirrored=self.mirrored
        )
        self.history_manager.push(state)
        
        # 更新按钮状态
        self._update_undo_redo_buttons()
    
    def _restore_state(self, state):
        """从历史记录恢复图片状态
        
        Args:
            state: ImageState对象，包含要恢复的图片状态
        """
        if state is None:
            return
        
        # 锁定历史记录，防止恢复状态时添加新记录
        self.history_manager.lock()
        
        # 恢复状态
        self.image_copy = state.image_copy.copy() if state.image_copy else None
        self.image_copy_resized = state.image_copy_resized.copy() if state.image_copy_resized else None
        self.modified_img = state.modified_img.copy() if state.modified_img else None
        self.modified_img_resized = state.modified_img_resized.copy() if state.modified_img_resized else None
        self.original_image = state.original_image.copy() if state.original_image else None
        self.original_image_resized = state.original_image_resized.copy() if state.original_image_resized else None
        self.mirrored = state.mirrored
        
        # 更新图片大小
        if self.image_copy_resized:
            self.current_resized_image_size = self.image_copy_resized.size
        if self.image_copy:
            self.current_image_size = self.image_copy.size
        
        # 更新显示
        if self.image_copy_resized:
            im = ImageTk.PhotoImage(self.image_copy_resized)
            self.show_image(modified=im)
        
        # 解锁历史记录
        self.history_manager.unlock()
        
        # 更新按钮状态
        self._update_undo_redo_buttons()
        
        # 比较图片，更新保存按钮状态
        self.compare_images()
    
    def undo(self):
        """撤销操作"""
        if not self.history_manager.can_undo():
            return
        
        # 如果当前是第一步，不保存当前状态
        if self.history_manager.current_index == 0:
            return
        
        # 撤销到上一个状态
        previous_state = self.history_manager.undo()
        self._restore_state(previous_state)
    
    def redo(self):
        """重做操作"""
        if not self.history_manager.can_redo():
            return
        
        # 重做到下一个状态
        next_state = self.history_manager.redo()
        self._restore_state(next_state)
    
    def _update_undo_redo_buttons(self):
        """更新undo/redo按钮状态"""
        if hasattr(self, 'undo_b') and self.undo_b:
            if self.history_manager.can_undo():
                self.undo_b.configure(state='normal')
            else:
                self.undo_b.configure(state='disabled')
        
        if hasattr(self, 'redo_b') and self.redo_b:
            if self.history_manager.can_redo():
                self.redo_b.configure(state='normal')
            else:
                self.redo_b.configure(state='disabled')
    
    def clear_history(self):
        """清空历史记录"""
        self.history_manager.clear()
        self._update_undo_redo_buttons()
    
    # 原图对比功能方法
    def start_comparison(self, event=None):
        """开始原图对比（鼠标按下时）"""
        if self.original_image and not self.error:
            self.original_comparison.show_original(self)
    
    def end_comparison(self, event=None):
        """结束原图对比（鼠标释放时）"""
        if self.original_image and not self.error:
            self.original_comparison.show_edited(self)
    
    def toggle_comparison(self):
        """切换原图对比状态"""
        if self.original_image and not self.error:
            self.original_comparison.toggle(self)
            
            # 更新按钮显示状态
            if hasattr(self, 'compare_b') and self.compare_b:
                if self.original_comparison.is_showing():
                    # 可以在这里改变按钮样式，表示正在显示原图
                    pass
                else:
                    # 恢复按钮样式
                    pass
    
    def exit_window(self):
        """退出窗口"""
        self.destroy()


if __name__ == "__main__":
    start = ImageEditor()
