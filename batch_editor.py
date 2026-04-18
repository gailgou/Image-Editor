import time
import tkinter as tk
from tkinter import colorchooser
from tkinter import messagebox
from tkinter import filedialog
from PIL import ImageTk, Image
import PIL
from PIL import ImageDraw
import os

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
    HEIC_SUPPORTED = True
except ImportError:
    HEIC_SUPPORTED = False

from config import UIConfig, ImageConfig, SliderConfig, WindowConfig
from utils import mouse_hover, mouse_not_hover
from image_processor import ImageTransformation, ImageComparison, ImageResizer, ImageAdjustment
from draw_tool import DrawTool
from crop_tool import CropTool
from watermark_tool import WatermarkTool
from background_tool import BackgroundTool
from global_features import HistoryManager, OriginalCompare
from filters import FilterProcessor


class ImageState:
    """单张图片的状态管理类"""
    
    def __init__(self, image_path):
        self.image_path = image_path
        self.original_image = None
        self.modified_img = None
        self.image_copy = None
        self.original_image_resized = None
        self.modified_img_resized = None
        self.image_copy_resized = None
        self.current_image_size = None
        self.current_resized_image_size = None
        self.original_hash = None
        self.mirrored = False
        self.has_changes = False
        
        self.filter_info = None
        self.adjustments_info = {
            'contrast': 1.0,
            'sharpness': 1.0,
            'brightness': 1.0
        }
        
        self.original_base_image = None
        self.original_base_image_resized = None


class BatchImageEditor(tk.Tk):
    """批量图片编辑器主窗口类"""
    
    MAX_IMAGES = 5
    THUMBNAIL_SIZE = (80, 60)
    
    def __init__(self, run_mainloop=True, from_home=False):
        super().__init__()
        
        self.from_home = from_home
        
        self._init_config()
        self._init_batch_state()
        self._init_processors()
        
        self._create_splash_screen()
        self._create_main_window()
        
        # 立即设置全屏
        self.wm_attributes('-fullscreen', True)
        
        self._add_back_button()
        
        self.show_splash_screen()
        
        if run_mainloop:
            self.mainloop()
    
    def _init_config(self):
        """初始化配置"""
        self.button_background = 'grey'
        self.max_height = ImageConfig.MAX_HEIGHT
        self.max_width = ImageConfig.MAX_WIDTH
        self.degree = ImageConfig.ROTATE_DEGREE
        self.delay = ImageConfig.SPLASH_SCREEN_DELAY
        self.is_batch_mode = True
    
    def _init_batch_state(self):
        """初始化批量状态"""
        self.image_states = []
        self.current_index = 0
        self.thumbnail_buttons = []
        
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
        self.mirrored = False
        
        self.x = 8
        self.loading_label = None
    
    def _init_processors(self):
        """初始化处理器"""
        self.image_transformation = ImageTransformation()
        self.image_comparison = ImageComparison()
        self.image_resizer = ImageResizer()
        self.image_adjustment = ImageAdjustment()
        self.filter_processor = FilterProcessor()
        
        self.history_manager = HistoryManager()
        self.original_compare = None
        
        self.draw_tool = None
        self.crop_tool = None
        self.watermark_tool = None
        self.background_tool = None
        
        self.undo_b = None
        self.redo_b = None
    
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
            self, text='Batch Mode - Developed by Ritik', 
            foreground="white", font="lucida 10 bold", 
            background='#1e2329'
        )
        self.developer_label.place(x=350, y=260)
    
    def _create_main_window(self):
        """创建主窗口"""
        self._load_icons()
        self._create_toolbars()
        
        self.draw_tool = DrawTool(self, self.image_canvas)
        self.crop_tool = CropTool(self, self.image_canvas)
        self.watermark_tool = WatermarkTool(self, self.image_canvas)
        self.background_tool = BackgroundTool(self, self.image_canvas)
        
        self._create_buttons()
        
        self.original_compare = OriginalCompare(self, self.image_canvas, self.history_manager)
        self.original_compare.create_compare_button(self.center_toolbar)
        
        self._setup_tools()
        
        self._create_draw_toolbar()
        self._create_watermark_toolbar()
        self._create_background_toolbar()
    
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
        
        self.main_content = tk.Frame(self.image_editor_window, background=UIConfig.CANVAS_BACKGROUND)
        self.main_content.pack(fill="both", expand=True)
        
        self.image_canvas = tk.Canvas(
            self.main_content, 
            bd=0, 
            highlightbackground="black", 
            background=UIConfig.CANVAS_BACKGROUND
        )
        self.image_canvas.bind('<B1-Motion>', self._on_mouse_drag)
        self.image_canvas.bind('<ButtonPress-1>', self._on_mouse_press)
        self.image_canvas.bind('<ButtonRelease-1>', self._on_mouse_release)
        self.image_canvas.pack(fill="both", expand=True)
        
        self.thumbnail_toolbar = tk.Frame(
            self.main_content, 
            background="#1a252f", 
            height=80
        )
        self.thumbnail_toolbar.pack(fill="x", side="bottom")
        self.thumbnail_toolbar.pack_propagate(False)
        
        self.thumbnail_container = tk.Frame(self.thumbnail_toolbar, background="#1a252f")
        self.thumbnail_container.pack(fill="both", expand=True, padx=10, pady=5)
        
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
        self.open_image_button = self._create_toolbar_button(
            self.left_toolbar, "Open (Max 5)", self.open_image_small_icon,
            self.open_multiple_images
        )
        
        self.save_b = self._create_toolbar_button(
            self.left_toolbar, "Save All", self.save_icon,
            self.batch_save, state='disabled'
        )
        
        self.apply_all_b = self._create_toolbar_button(
            self.left_toolbar, "Apply All", self.save_icon,
            self.apply_to_all, state='disabled',
            bg="#f39c12", hover_bg="#e67e22"
        )
        
        self.reset_b = self._create_toolbar_button(
            self.left_toolbar, "Reset", self.reset_icon,
            self.reset
        )
        
        self.undo_b = self._create_toolbar_button(
            self.left_toolbar, "Undo", self.reset_icon,
            self.undo, state='disabled'
        )
        
        self.redo_b = self._create_toolbar_button(
            self.left_toolbar, "Redo", self.reset_icon,
            self.redo, state='disabled'
        )
        
        tk.Frame(self.left_toolbar, width=2, background="#1a252f").pack(side="left", fill="y", padx=10)
        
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
        
        self.watermark_b = self._create_toolbar_button(
            self.center_toolbar, "Watermark", self.unchecked_icon,
            self.activate_watermark
        )
        
        self.background_b = self._create_toolbar_button(
            self.center_toolbar, "Background", self.unchecked_icon,
            self.activate_background
        )
        
        tk.Frame(self.center_toolbar, width=2, background="#1a252f").pack(side="left", fill="y", padx=10)
        
        self.rotate_b = self._create_toolbar_button(
            self.center_toolbar, "Rotate", self.rotate_icon,
            self.rotate
        )
        
        self.flip_b = self._create_toolbar_button(
            self.center_toolbar, "Flip", self.flip_icon,
            self.mirror
        )
        
        tk.Frame(self.center_toolbar, width=2, background="#1a252f").pack(side="left", fill="y", padx=10)
        
        self.crop_save = self._create_toolbar_button(
            self.image_editor_window, "Apply Crop", self.save_icon,
            self.crop_image,
            bg="#27ae60", hover_bg="#229954"
        )
        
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
        
        exit_window = self._create_toolbar_button(
            self.right_toolbar, "Exit", self.power_off_icon,
            self.exit_window,
            bg="#e74c3c", hover_bg="#c0392b"
        )
        
        mode_label = tk.Label(
            self.bottom_left, text="Batch Mode", 
            background=UIConfig.BOTTOM_TOOLBAR_COLOR,
            foreground="#f39c12", 
            font="lucida 9 bold"
        )
        mode_label.pack(side="left")
        
        self.status_bar = tk.Label(
            self.bottom_right, 
            background=UIConfig.BOTTOM_TOOLBAR_COLOR,
            foreground="#ecf0f1", 
            font="lucida 10 bold"
        )
        self.status_bar.pack(side="right")
        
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
    
    def _add_back_button(self):
        """添加返回首页按钮"""
        if not self.from_home:
            return
        
        back_b = self._create_toolbar_button(
            self.right_toolbar, "Back to Home", self.power_off_icon,
            self.exit_window,
            bg="#3498db", hover_bg="#2980b9"
        )
    
    def _create_draw_toolbar(self):
        """创建绘图工具栏"""
        self.draw_tool.set_icons(
            self.checked_icon, 
            self.unchecked_icon, 
            self.color_picker_icon
        )
        
        self.draw_tool.create_draw_toolbar(self.image_editor_window, self.top_toolbar)
    
    def _create_watermark_toolbar(self):
        """创建水印工具栏"""
        self.watermark_tool.set_icons(
            self.checked_icon, 
            self.unchecked_icon, 
            self.color_picker_icon
        )
        
        self.watermark_tool.create_watermark_toolbar(self.image_editor_window, self.top_toolbar)
    
    def _create_background_toolbar(self):
        """创建背景工具栏"""
        self.background_tool.set_icons(
            self.checked_icon, 
            self.unchecked_icon, 
            self.color_picker_icon
        )
        
        self.background_tool.create_background_toolbar(self.image_editor_window, self.top_toolbar)
    
    def _setup_tools(self):
        """设置工具的按钮引用"""
        self.draw_tool.set_buttons(
            self.draw_b, 
            self.crop_b, 
            self.adjust_b, 
            self.filter_b
        )
        
        self.crop_tool.set_buttons(
            self.crop_b, 
            self.crop_save, 
            self.draw_b, 
            self.adjust_b, 
            self.filter_b
        )
        
        self.watermark_tool.set_buttons(
            self.watermark_b,
            self.crop_b, 
            self.draw_b, 
            self.adjust_b, 
            self.filter_b,
            self.background_b,
            self.reset_b,
            self.undo_b,
            self.redo_b,
            self.open_image_button,
            self.delete_b,
            self.rotate_b,
            self.flip_b
        )
        
        self.background_tool.set_buttons(
            self.background_b,
            self.crop_b, 
            self.draw_b, 
            self.adjust_b, 
            self.filter_b,
            self.watermark_b,
            self.reset_b,
            self.undo_b,
            self.redo_b,
            self.open_image_button,
            self.delete_b,
            self.rotate_b,
            self.flip_b
        )
        
        self.crop_tool.set_icons(
            self.checked_icon, 
            self.unchecked_icon, 
            self.save_icon
        )
    
    def _update_tools_image_info(self):
        """更新工具的图像信息"""
        self.draw_tool.update_image_info(
            self.image_before_draw,
            self.current_image_size,
            self.current_resized_image_size,
            self.image_x_co,
            self.image_y_co
        )
        
        self.crop_tool.update_image_info(
            self.current_image_size,
            self.current_resized_image_size,
            self.image_x_co,
            self.image_y_co
        )
        
        self.watermark_tool.update_image_info(
            self.image_before_draw,
            self.current_image_size,
            self.current_resized_image_size,
            self.image_x_co,
            self.image_y_co
        )
        
        self.background_tool.update_image_info(
            self.image_before_draw,
            self.current_image_size,
            self.current_resized_image_size,
            self.image_x_co,
            self.image_y_co
        )
    
    def _on_mouse_press(self, event):
        """鼠标按下事件"""
        self.crop_tool.start_crop(event)
        self.draw_tool.set_mouse_pos(event.x, event.y)
    
    def _on_mouse_drag(self, event):
        """鼠标拖动事件"""
        self.crop_tool.draw_crop_rect(event)
        self.draw_tool.draw(event)
    
    def _on_mouse_release(self, event):
        """鼠标释放事件"""
        self.crop_tool.end_crop(event)
    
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
    
    def open_multiple_images(self):
        """打开多张图片"""
        filetypes = [('All supported', '*.jpg *.jpeg *.png'), 
                     ('jpg', '*.jpg'), ('png', '*.png'), ('jpeg', '*.jpeg')]
        if HEIC_SUPPORTED:
            filetypes[0] = ('All supported', '*.jpg *.jpeg *.png *.heic')
            filetypes.append(('heic', '*.heic'))
        
        files = filedialog.askopenfilenames(filetypes=filetypes)
        
        if not files:
            return
        
        if len(files) > self.MAX_IMAGES:
            messagebox.showwarning("警告", f"最多只能选择 {self.MAX_IMAGES} 张图片")
            files = files[:self.MAX_IMAGES]
        
        self.image_states = []
        self.image_paths = list(files)
        
        for file_path in self.image_paths:
            state = ImageState(file_path)
            self.image_states.append(state)
        
        self.current_index = 0
        self._load_current_image()
        self._update_thumbnails()
        
        self.delete_b.configure(state="normal")
        self.apply_all_b.configure(state="normal")
    
    def _load_current_image(self):
        """加载当前索引的图片"""
        if not self.image_states:
            return
        
        state = self.image_states[self.current_index]
        
        if state.original_image is None:
            try:
                self.photo_image_object(state.image_path)
                state.original_image = self.original_image
                state.modified_img = self.modified_img
                state.image_copy = self.image_copy
                state.original_image_resized = self.original_image_resized
                state.modified_img_resized = self.modified_img_resized
                state.image_copy_resized = self.image_copy_resized
                state.current_image_size = self.current_image_size
                state.current_resized_image_size = self.current_resized_image_size
                state.original_hash = self.original_hash
                
                if state.original_base_image is None:
                    state.original_base_image = self.original_image.copy()
                    state.original_base_image_resized = self.original_image_resized.copy()
            except Exception as e:
                self.original_image = None
                self.image_canvas.image = ''
                self.error_b.place(x=600, y=380)
                self.error = True
                return
        else:
            self.original_image = state.original_image
            self.modified_img = state.modified_img
            self.image_copy = state.image_copy
            self.original_image_resized = state.original_image_resized
            self.modified_img_resized = state.modified_img_resized
            self.image_copy_resized = state.image_copy_resized
            self.current_image_size = state.current_image_size
            self.current_resized_image_size = state.current_resized_image_size
            self.original_hash = state.original_hash
            self.mirrored = state.mirrored
        
        self._show_current_image()
    
    def _show_current_image(self):
        """显示当前图片"""
        if not self.image_states:
            return
        
        state = self.image_states[self.current_index]
        self.status_bar.configure(text=f"Image  :  {self.current_index + 1}  of  {len(self.image_states)}")
        
        if self.error:
            self.error_b.place_forget()
            self.error = None
        
        im = ImageTk.PhotoImage(self.image_copy_resized)
        
        canvas_width = self.image_canvas.winfo_width()
        canvas_height = self.image_canvas.winfo_height()
        
        if canvas_width <= 1:
            canvas_width = self.winfo_screenwidth()
        if canvas_height <= 1:
            canvas_height = self.winfo_screenheight() - 180
        
        image_width, image_height = self.current_resized_image_size[0], self.current_resized_image_size[1]
        self.image_x_co = (canvas_width / 2) - image_width / 2
        self.image_y_co = (canvas_height / 2) - image_height / 2
        self.image_canvas.image = im
        
        self._update_tools_image_info()
        
        if image_height < canvas_height:
            self.image_canvas.create_image(self.image_x_co, self.image_y_co, image=im, anchor="nw")
        else:
            self.image_canvas.create_image(self.image_x_co, 0, image=im, anchor="nw")
        
        self._update_thumbnail_selection()
        self._check_for_changes()
    
    def _update_thumbnails(self):
        """更新缩略图显示"""
        for widget in self.thumbnail_container.winfo_children():
            widget.destroy()
        
        self.thumbnail_buttons = []
        
        for i, state in enumerate(self.image_states):
            try:
                img = Image.open(state.image_path)
                img.thumbnail(self.THUMBNAIL_SIZE, Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                
                frame = tk.Frame(self.thumbnail_container, background="#2d3436", padx=2, pady=2)
                frame.pack(side="left", padx=5)
                
                btn = tk.Button(
                    frame,
                    image=photo,
                    command=lambda idx=i: self._switch_to_image(idx),
                    bd=0,
                    cursor="hand2",
                    bg="#2d3436"
                )
                btn.image = photo
                btn.pack()
                
                label = tk.Label(
                    frame,
                    text=f"{i+1}",
                    font=("Arial", 8),
                    fg="white",
                    bg="#2d3436"
                )
                label.pack()
                
                self.thumbnail_buttons.append((frame, btn, label))
            except Exception as e:
                print(f"Error creating thumbnail for {state.image_path}: {e}")
        
        self._update_thumbnail_selection()
    
    def _update_thumbnail_selection(self):
        """更新缩略图选中状态"""
        for i, (frame, btn, label) in enumerate(self.thumbnail_buttons):
            if i == self.current_index:
                frame.configure(background="#f39c12")
                btn.configure(background="#f39c12")
                label.configure(background="#f39c12")
            else:
                state = self.image_states[i]
                if state.has_changes:
                    frame.configure(background="#27ae60")
                    btn.configure(background="#27ae60")
                    label.configure(background="#27ae60")
                else:
                    frame.configure(background="#2d3436")
                    btn.configure(background="#2d3436")
                    label.configure(background="#2d3436")
    
    def _switch_to_image(self, index):
        """切换到指定索引的图片"""
        if index == self.current_index:
            return
        
        self._save_current_state()
        
        self.current_index = index
        self._load_current_image()
    
    def _save_current_state(self):
        """保存当前图片的状态"""
        if not self.image_states:
            return
        
        state = self.image_states[self.current_index]
        state.original_image = self.original_image
        state.modified_img = self.modified_img
        state.image_copy = self.image_copy
        state.original_image_resized = self.original_image_resized
        state.modified_img_resized = self.modified_img_resized
        state.image_copy_resized = self.image_copy_resized
        state.current_image_size = self.current_image_size
        state.current_resized_image_size = self.current_resized_image_size
        state.original_hash = self.original_hash
        state.mirrored = self.mirrored
        
        if self.original_hash != self.image_comparison.get_image_hash(self.image_copy_resized):
            state.has_changes = True
    
    def _check_for_changes(self):
        """检查是否有修改并更新按钮状态"""
        has_any_changes = any(state.has_changes for state in self.image_states)
        if has_any_changes:
            self.save_b.configure(state="normal")
        else:
            self.save_b.configure(state="disabled")
    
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
    
    def previous_image(self):
        """上一张图像"""
        if self.image_states and self.current_index > 0:
            self._save_current_state()
            self.current_index -= 1
            self._load_current_image()
    
    def next_image(self):
        """下一张图像"""
        if self.image_states and self.current_index < len(self.image_states) - 1:
            self._save_current_state()
            self.current_index += 1
            self._load_current_image()
    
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
            
            self.save_history()
            
            im = ImageTk.PhotoImage(self.modified_img_resized)
            self._show_current_image_with_modified(im)
            
            self._mark_current_as_changed()
    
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
            
            self.save_history()
            
            im = ImageTk.PhotoImage(self.modified_img_resized)
            self._show_current_image_with_modified(im)
            
            self._mark_current_as_changed()
    
    def _show_current_image_with_modified(self, modified_im):
        """显示修改后的图片"""
        if not self.image_states:
            return
        
        state = self.image_states[self.current_index]
        self.status_bar.configure(text=f"Image  :  {self.current_index + 1}  of  {len(self.image_states)}")
        
        if self.error:
            self.error_b.place_forget()
            self.error = None
        
        canvas_width = self.image_canvas.winfo_width()
        canvas_height = self.image_canvas.winfo_height()
        
        if canvas_width <= 1:
            canvas_width = self.winfo_screenwidth()
        if canvas_height <= 1:
            canvas_height = self.winfo_screenheight() - 180
        
        image_width, image_height = self.current_resized_image_size[0], self.current_resized_image_size[1]
        self.image_x_co = (canvas_width / 2) - image_width / 2
        self.image_y_co = (canvas_height / 2) - image_height / 2
        self.image_canvas.image = modified_im
        
        self._update_tools_image_info()
        
        if image_height < canvas_height:
            self.image_canvas.create_image(self.image_x_co, self.image_y_co, image=modified_im, anchor="nw")
        else:
            self.image_canvas.create_image(self.image_x_co, 0, image=modified_im, anchor="nw")
    
    def _mark_current_as_changed(self):
        """标记当前图片已修改"""
        if self.image_states:
            self.image_states[self.current_index].has_changes = True
            self._update_thumbnail_selection()
            self._check_for_changes()
    
    def activate_draw(self):
        """激活绘图模式"""
        if self.original_image and not self.error:
            self._update_tools_image_info()
            self.draw_tool.activate_draw()
    
    def activate_crop(self):
        """激活裁剪模式"""
        if self.original_image and not self.error:
            self._update_tools_image_info()
            self.crop_tool.activate_crop()
    
    def activate_watermark(self):
        """激活水印模式"""
        if self.original_image and not self.error:
            self._update_tools_image_info()
            self.watermark_tool.activate_watermark()
    
    def activate_background(self):
        """激活背景模式"""
        if self.original_image and not self.error:
            self._update_tools_image_info()
            self.background_tool.activate_background()
    
    def crop_image(self):
        """裁剪图像"""
        self.crop_tool.crop_image()
        self._mark_current_as_changed()
    
    def image_after_draw(self):
        """绘图后应用"""
        self.draw_tool.image_after_draw()
        self._mark_current_as_changed()
    
    def cancel_draw(self):
        """取消绘图"""
        self.draw_tool.cancel_draw()
    
    def change_pencil_size(self, size):
        """改变铅笔大小"""
        self.draw_tool.change_pencil_size(size)
    
    def choose_color(self):
        """选择颜色"""
        self.draw_tool.choose_color()
    
    def batch_save(self):
        """批量保存所有图片"""
        if not self.image_states:
            messagebox.showinfo("提示", "没有需要保存的图片")
            return
        
        save_dir = filedialog.askdirectory(title="选择保存目录")
        if not save_dir:
            return
        
        saved_count = 0
        for i, state in enumerate(self.image_states):
            if state.has_changes:
                base_name = os.path.basename(state.image_path)
                name, ext = os.path.splitext(base_name)
                save_path = os.path.join(save_dir, f"{name}_edited{ext}")
                
                try:
                    state.image_copy.save(save_path)
                    saved_count += 1
                    state.has_changes = False
                except Exception as e:
                    messagebox.showerror("错误", f"保存图片 {base_name} 失败: {e}")
        
        if saved_count > 0:
            messagebox.showinfo("成功", f"已保存 {saved_count} 张图片")
            self._update_thumbnail_selection()
            self._check_for_changes()
        else:
            messagebox.showinfo("提示", "没有需要保存的修改")
    
    def apply_to_all(self):
        """将当前图片的效果应用到所有图片"""
        if not self.image_states or len(self.image_states) <= 1:
            messagebox.showinfo("提示", "需要至少2张图片才能应用全部效果")
            return
        
        current_state = self.image_states[self.current_index]
        
        if not current_state.has_changes:
            messagebox.showinfo("提示", "当前图片没有修改")
            return
        
        result = messagebox.askyesno(
            "确认",
            "将当前图片的效果应用到所有图片？\n此操作会复制当前图片的处理状态到所有其他图片。"
        )
        
        if not result:
            return
        
        current_image = current_state.image_copy
        current_resized = current_state.image_copy_resized
        
        applied_count = 0
        for i, state in enumerate(self.image_states):
            if i != self.current_index:
                try:
                    if state.original_base_image is None:
                        state.original_base_image = Image.open(state.image_path)
                    
                    temp_img = state.original_base_image.copy()
                    target_size = current_image.size
                    
                    if temp_img.size != target_size:
                        temp_img = temp_img.resize(target_size, Image.Resampling.LANCZOS)
                    
                    state.image_copy = current_image.copy()
                    state.image_copy_resized = current_resized.copy()
                    state.modified_img = current_image.copy()
                    state.modified_img_resized = current_resized.copy()
                    
                    state.current_image_size = current_image.size
                    state.current_resized_image_size = current_resized.size
                    
                    state.filter_info = current_state.filter_info
                    state.adjustments_info = current_state.adjustments_info.copy()
                    
                    state.has_changes = True
                    applied_count += 1
                    
                except Exception as e:
                    print(f"Error applying to image {i}: {e}")
        
        self._update_thumbnail_selection()
        self._check_for_changes()
        
        if applied_count > 0:
            messagebox.showinfo("成功", f"已将效果应用到 {applied_count} 张图片\n点击缩略图可查看效果")
        else:
            messagebox.showinfo("提示", "没有图片需要应用效果")
    
    def reset(self):
        """重置图像"""
        if self.original_image and not self.error:
            if self.draw_tool and self.draw_tool.draw_active:
                self.draw_tool.reset()
            elif self.crop_tool and self.crop_tool.crop_active:
                self.crop_tool.reset()
            elif self.watermark_tool and self.watermark_tool.watermark_active:
                self.watermark_tool.reset()
            elif self.background_tool and self.background_tool.background_active:
                self.background_tool.reset()
            else:
                if self.image_states:
                    state = self.image_states[self.current_index]
                    state.original_image = None
                    state.modified_img = None
                    state.image_copy = None
                    state.original_image_resized = None
                    state.modified_img_resized = None
                    state.image_copy_resized = None
                    state.mirrored = False
                    state.has_changes = False
                    
                    self._load_current_image()
            
            self.delete_b.configure(state="normal")
    
    def open_adjustment_window(self):
        """打开调整窗口"""
        if self.original_image and not self.error:
            self.delete_b.configure(state="disable")
            from ui_components import Adjustments
            Adjustments(
                self, self.image_copy, self.modified_img, 
                self.image_copy_resized, self.modified_img_resized
            )
    
    def open_filter_window(self):
        """打开滤镜窗口"""
        if self.original_image and not self.error:
            self.delete_b.configure(state="disable")
            from ui_components import Filters
            Filters(
                self, self.image_copy, self.modified_img, 
                self.image_copy_resized, self.modified_img_resized
            )
    
    def delete(self):
        """删除当前图片"""
        if not self.image_states:
            return
        
        if len(self.image_states) <= 1:
            messagebox.showwarning("警告", "至少需要保留1张图片")
            return
        
        result = messagebox.askyesno("确认", "确定要删除当前图片吗？")
        if not result:
            return
        
        del self.image_states[self.current_index]
        del self.image_paths[self.current_index]
        
        if self.current_index >= len(self.image_states):
            self.current_index = len(self.image_states) - 1
        
        if self.image_states:
            self._load_current_image()
            self._update_thumbnails()
        else:
            self.status_bar.configure(text="")
            self.image_canvas.image = ''
            self.delete_b.configure(state="disabled")
            self.apply_all_b.configure(state="disabled")
    
    def compare_images(self):
        """比较图像"""
        if self.original_hash != self.image_comparison.get_image_hash(self.image_copy_resized):
            self.save_b.configure(state="normal")
        else:
            self.save_b.configure(state='disable')
    
    def save_history(self):
        """保存当前状态到历史记录"""
        if self.image_copy and self.image_copy_resized:
            self.history_manager.push(
                self.image_copy,
                self.image_copy_resized,
                self.current_image_size,
                self.current_resized_image_size,
                self.mirrored
            )
            self._update_undo_redo_buttons()
    
    def _update_undo_redo_buttons(self):
        """更新 undo/redo 按钮状态"""
        if self.undo_b and self.redo_b:
            if self.history_manager.can_undo():
                self.undo_b.configure(state="normal")
            else:
                self.undo_b.configure(state="disabled")
            
            if self.history_manager.can_redo():
                self.redo_b.configure(state="normal")
            else:
                self.redo_b.configure(state="disabled")
    
    def undo(self):
        """撤销上一步操作"""
        state = self.history_manager.undo()
        if state:
            self._restore_state(state)
            self._update_undo_redo_buttons()
    
    def redo(self):
        """恢复上一步操作"""
        state = self.history_manager.redo()
        if state:
            self._restore_state(state)
            self._update_undo_redo_buttons()
    
    def _restore_state(self, state):
        """恢复状态"""
        self.image_copy = state['image_copy']
        self.image_copy_resized = state['image_copy_resized']
        self.current_image_size = state['current_image_size']
        self.current_resized_image_size = state['current_resized_image_size']
        self.mirrored = state['mirrored']
        
        self.compare_images()
        
        im = ImageTk.PhotoImage(self.image_copy_resized)
        self._show_current_image_with_modified(im)
        
        self._mark_current_as_changed()
    
    def exit_window(self):
        """退出窗口"""
        self.destroy()
        
        if self.from_home:
            from home_window import HomeWindow
            home = HomeWindow()
