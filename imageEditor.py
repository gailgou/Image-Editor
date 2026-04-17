import time
import tkinter as tk
from tkinter import colorchooser
from tkinter import messagebox
from tkinter import filedialog
from PIL import ImageTk, Image
import PIL
import imagehash
from PIL import ImageDraw
from PIL import ImageEnhance
from PIL import ImageFilter

import os
from PIL import ImageOps


class ImageEditor(tk.Tk):
    def __init__(self):
        super().__init__()

        # code for the splash screen
        self.wm_overrideredirect(1)
        self.configure(background="black")

        window_width, window_height = 500, 320
        screen_width, screen_height = self.winfo_screenwidth(), self.winfo_screenheight()

        x_co = int(screen_width / 2 - window_width / 2)
        y_co = int(screen_height / 2 - window_height / 2) - 50



        self.loading_label = None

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

        self.delay = 50

        self.developer_label = tk.Label(self, text='Developed by Ritik', foreground="white",
                                        font="lucida 10 bold", background='#1e2329')
        self.developer_label.place(x=350, y=260)

        self.x = 8

        # code for the image editor

        self.button_background = 'grey'
        self.original_image_resized = None
        self.image_copy_resized = None
        self.modified_img_resized = None
        self.image_before_draw = None
        self.draw_active = False
        self.crop_active = False
        self.mirrored = False
        self.current_index = None
        self.image_paths = []
        self.lines_drawn = []
        self.current_image_size = None
        self.current_resized_image_size = None
        self.original_image = None
        self.modified_img = None
        self.image_copy = None
        self.rect = None
        self.event_x = self.event_y = None  # to store the bottom right corner's coordinates(for cropping)
        self.rectangles = []
        self.point_x = self.point_y = None
        self.image_x_co = self.image_y_co = None
        self.original_hash = None

        self.max_height = 812
        self.max_width = 1220

        self.degree = 90
        self.error = None

        flip_icon = Image.open('images_ie/flip2_ie.png')
        flip_icon = flip_icon.resize((25, 25), Image.Resampling.LANCZOS)
        flip_icon = ImageTk.PhotoImage(flip_icon)

        rotate_icon = Image.open('images_ie/rotate_ie.png')
        rotate_icon = rotate_icon.resize((25, 25), Image.Resampling.LANCZOS)
        rotate_icon = ImageTk.PhotoImage(rotate_icon)

        next_icon = Image.open('images_ie/right_ie.png')
        next_icon = next_icon.resize((25, 25), Image.Resampling.LANCZOS)
        next_icon = ImageTk.PhotoImage(next_icon)

        previous_icon = Image.open('images_ie/left_ie.png')
        previous_icon = previous_icon.resize((25, 25), Image.Resampling.LANCZOS)
        previous_icon = ImageTk.PhotoImage(previous_icon)

        adjust_icon = Image.open('images_ie/adjust_ie.png')
        adjust_icon = adjust_icon.resize((25, 25), Image.Resampling.LANCZOS)
        adjust_icon = ImageTk.PhotoImage(adjust_icon)

        filter_icon = Image.open('images_ie/filter_ie.png')
        filter_icon = filter_icon.resize((25, 25), Image.Resampling.LANCZOS)
        filter_icon = ImageTk.PhotoImage(filter_icon)

        save_icon = Image.open('images_ie/save_ie.png')
        save_icon = save_icon.resize((25, 25), Image.Resampling.LANCZOS)
        save_icon = ImageTk.PhotoImage(save_icon)

        delete_icon = Image.open('images_ie/delete_ie.png')
        delete_icon = delete_icon.resize((25, 25), Image.Resampling.LANCZOS)
        delete_icon = ImageTk.PhotoImage(delete_icon)

        power_off_icon = Image.open('images_ie/power-button_ie.png')
        power_off_icon = power_off_icon.resize((25, 25), Image.Resampling.LANCZOS)
        power_off_icon = ImageTk.PhotoImage(power_off_icon)

        self.error_icon = Image.open('images_ie/error_ie.png')
        self.error_icon = self.error_icon.resize((50, 50), Image.Resampling.LANCZOS)
        self.error_icon = ImageTk.PhotoImage(self.error_icon)

        self.open_image_icon = Image.open('images_ie/open_image_ie.png')
        self.open_image_icon = self.open_image_icon.resize((150, 120), Image.Resampling.LANCZOS)
        self.open_image_icon = ImageTk.PhotoImage(self.open_image_icon)

        self.open_image_small_icon = Image.open('images_ie/open_image_ie.png')
        self.open_image_small_icon = self.open_image_small_icon.resize((50, 40), Image.Resampling.LANCZOS)
        self.open_image_small_icon = ImageTk.PhotoImage(self.open_image_small_icon)

        self.checked_icon = Image.open('images_ie/checked_ie.png')
        self.checked_icon = self.checked_icon.resize((25, 25), Image.Resampling.LANCZOS)
        self.checked_icon = ImageTk.PhotoImage(self.checked_icon)

        self.unchecked_icon = Image.open('images_ie/unchecked_ie.png')
        self.unchecked_icon = self.unchecked_icon.resize((25, 25), Image.Resampling.LANCZOS)
        self.unchecked_icon = ImageTk.PhotoImage(self.unchecked_icon)

        reset_icon = Image.open('images_ie/reset_ie.png')
        reset_icon = reset_icon.resize((25, 25), Image.Resampling.LANCZOS)
        reset_icon = ImageTk.PhotoImage(reset_icon)

        color_picker_icon = Image.open('images_ie/color_picker_ie.png')
        color_picker_icon = color_picker_icon.resize((25, 25), Image.Resampling.LANCZOS)
        color_picker_icon = ImageTk.PhotoImage(color_picker_icon)

        self.top_toolbar_color = "#2d3436"
        self.bottom_toolbar_color = "#2d3436"
        self.button_normal_color = "#ffffff"
        self.button_hover_color = "#dfe6e9"
        self.button_text_color = "#2d3436"
        self.button_pressed_color = "#b2bec3"
        self.button_border_width = 2
        self.button_relief = "raised"

        self.top_toolbar = tk.Frame(self.image_editor_window, background=self.top_toolbar_color, height=50)
        self.top_toolbar.pack(fill="x")
        self.top_toolbar.pack_propagate(False)

        self.left_toolbar = tk.Frame(self.top_toolbar, background=self.top_toolbar_color)
        self.left_toolbar.pack(side="left", padx=10)

        self.center_toolbar = tk.Frame(self.top_toolbar, background=self.top_toolbar_color)
        self.center_toolbar.pack(side="left", padx=20, expand=True)

        self.right_toolbar = tk.Frame(self.top_toolbar, background=self.top_toolbar_color)
        self.right_toolbar.pack(side="right", padx=10)

        self.image_canvas = tk.Canvas(self.image_editor_window, bd=0, highlightbackground="black", background="#1a1a2e")
        self.image_canvas.bind('<B1-Motion>', self.draw_crop)
        self.image_canvas.bind('<ButtonPress-1>', self.get_mouse_pos)
        self.image_canvas.bind('<ButtonRelease-1>', self.button_release)
        self.image_canvas.pack(fill="both", expand=True)

        self.bottom_toolbar = tk.Frame(self.image_editor_window, background=self.bottom_toolbar_color, height=50)
        self.bottom_toolbar.pack(fill="x", side="bottom")
        self.bottom_toolbar.pack_propagate(False)
        self.bottom_toolbar.winfo_toplevel().attributes('-alpha', 0.9)

        self.bottom_left = tk.Frame(self.bottom_toolbar, background=self.bottom_toolbar_color)
        self.bottom_left.pack(side="left", padx=10)

        self.bottom_center = tk.Frame(self.bottom_toolbar, background=self.bottom_toolbar_color)
        self.bottom_center.pack(side="left", padx=20, expand=True)

        self.bottom_right = tk.Frame(self.bottom_toolbar, background=self.bottom_toolbar_color)
        self.bottom_right.pack(side="right", padx=10)

        self.open_image_button = tk.Button(self.left_toolbar, image=self.open_image_small_icon, compound="left",
                                            text="Open", font="lucida 10 bold", foreground=self.button_text_color,
                                            bd=0, background=self.button_normal_color, cursor="hand2",
                                            activebackground=self.button_hover_color,
                                            command=self.open_image, padx=10, pady=5)
        self.open_image_button.bind("<Enter>", lambda e: mouse_hover(self.open_image_button, color=self.button_hover_color))
        self.open_image_button.bind("<Leave>", lambda e: mouse_not_hover(self.open_image_button, color=self.button_normal_color))
        self.open_image_button.pack(side="left", padx=5)

        self.save_b = tk.Button(self.left_toolbar, text="Save", foreground=self.button_text_color, compound="left",
                                font="lucida 10 bold", state='disabled', image=save_icon, background=self.button_normal_color,
                                command=self.save, padx=10, pady=5, bd=0, cursor="hand2",
                                activebackground=self.button_hover_color)
        self.save_b.bind("<Enter>", lambda e: mouse_hover(self.save_b, color=self.button_hover_color))
        self.save_b.bind("<Leave>", lambda e: mouse_not_hover(self.save_b, color=self.button_normal_color))
        self.save_b.pack(side="left", padx=5)

        self.reset_b = tk.Button(self.left_toolbar, text="Reset", foreground=self.button_text_color, compound="left",
                                 font="lucida 10 bold", image=reset_icon, background=self.button_normal_color,
                                 command=self.reset, padx=10, pady=5, bd=0, cursor="hand2",
                                 activebackground=self.button_hover_color)
        self.reset_b.bind("<Enter>", lambda e: mouse_hover(self.reset_b, color=self.button_hover_color))
        self.reset_b.bind("<Leave>", lambda e: mouse_not_hover(self.reset_b, color=self.button_normal_color))
        self.reset_b.pack(side="left", padx=5)

        tk.Frame(self.left_toolbar, width=2, background="#1a252f").pack(side="left", fill="y", padx=10)

        self.adjust_b = tk.Button(self.center_toolbar, text="Adjust", foreground=self.button_text_color, compound="left",
                             font="lucida 10 bold", image=adjust_icon, background=self.button_normal_color,
                             cursor="hand2", command=self.open_adjustment_window, padx=10, pady=5, bd=0,
                             activebackground=self.button_hover_color)
        self.adjust_b.bind("<Enter>", lambda e: mouse_hover(self.adjust_b, color=self.button_hover_color))
        self.adjust_b.bind("<Leave>", lambda e: mouse_not_hover(self.adjust_b, color=self.button_normal_color))
        self.adjust_b.pack(side="left", padx=5)

        self.filter_b = tk.Button(self.center_toolbar, text="Filters", foreground=self.button_text_color, compound="left",
                             font="lucida 10 bold", image=filter_icon, background=self.button_normal_color,
                             cursor="hand2", command=self.open_filter_window, padx=10, pady=5, bd=0,
                             activebackground=self.button_hover_color)
        self.filter_b.bind("<Enter>", lambda e: mouse_hover(self.filter_b, color=self.button_hover_color))
        self.filter_b.bind("<Leave>", lambda e: mouse_not_hover(self.filter_b, color=self.button_normal_color))
        self.filter_b.pack(side="left", padx=5)

        self.draw_b = tk.Button(self.center_toolbar, text="Draw", image=self.unchecked_icon, foreground=self.button_text_color,
                                font="lucida 10 bold", compound="left", background=self.button_normal_color,
                                command=self.activate_draw, padx=10, pady=5, bd=0, cursor="hand2",
                                activebackground=self.button_hover_color)
        self.draw_b.bind("<Enter>", lambda e: mouse_hover(self.draw_b, color=self.button_hover_color))
        self.draw_b.bind("<Leave>", lambda e: mouse_not_hover(self.draw_b, color=self.button_normal_color))
        self.draw_b.pack(side="left", padx=5)

        self.crop_b = tk.Button(self.center_toolbar, text="Crop", image=self.unchecked_icon, foreground=self.button_text_color,
                                font="lucida 10 bold", compound="left", background=self.button_normal_color,
                                command=self.activate_crop, padx=10, pady=5, bd=0, cursor="hand2",
                                activebackground=self.button_hover_color)
        self.crop_b.bind("<Enter>", lambda e: mouse_hover(self.crop_b, color=self.button_hover_color))
        self.crop_b.bind("<Leave>", lambda e: mouse_not_hover(self.crop_b, color=self.button_normal_color))
        self.crop_b.pack(side="left", padx=5)

        tk.Frame(self.center_toolbar, width=2, background="#1a252f").pack(side="left", fill="y", padx=10)

        rotate_b = tk.Button(self.center_toolbar, text="Rotate", image=rotate_icon, background=self.button_normal_color,
                             command=self.rotate, padx=10, pady=5, bd=0, cursor="hand2",
                             foreground=self.button_text_color, font="lucida 10 bold", compound="left",
                             activebackground=self.button_hover_color)
        rotate_b.bind("<Enter>", lambda e: mouse_hover(rotate_b, color=self.button_hover_color))
        rotate_b.bind("<Leave>", lambda e: mouse_not_hover(rotate_b, color=self.button_normal_color))
        rotate_b.pack(side="left", padx=5)

        flip_b = tk.Button(self.center_toolbar, text="Flip", background=self.button_normal_color,
                           image=flip_icon, command=self.mirror, padx=10, pady=5, bd=0, cursor="hand2",
                           foreground=self.button_text_color, font="lucida 10 bold", compound="left",
                           activebackground=self.button_hover_color)
        flip_b.bind("<Enter>", lambda e: mouse_hover(flip_b, color=self.button_hover_color))
        flip_b.bind("<Leave>", lambda e: mouse_not_hover(flip_b, color=self.button_normal_color))
        flip_b.pack(side="left", padx=5)

        previous_b = tk.Button(self.bottom_center, text="Previous", image=previous_icon,
                               background=self.button_normal_color, command=self.previous_image,
                               padx=10, pady=5, bd=0, cursor="hand2", foreground=self.button_text_color,
                               font="lucida 10 bold", compound="left", activebackground=self.button_hover_color)
        previous_b.bind("<Enter>", lambda e: mouse_hover(previous_b, color=self.button_hover_color))
        previous_b.bind("<Leave>", lambda e: mouse_not_hover(previous_b, color=self.button_normal_color))
        previous_b.pack(side="left", padx=5)

        self.delete_b = tk.Button(self.bottom_center, text="Delete", background=self.button_normal_color, image=delete_icon,
                                  command=self.delete, padx=10, pady=5, bd=0, cursor="hand2",
                                  state="disable", foreground=self.button_text_color, font="lucida 10 bold",
                                  compound="left", activebackground=self.button_hover_color)
        self.delete_b.bind("<Enter>", lambda e: mouse_hover(self.delete_b, color=self.button_hover_color))
        self.delete_b.bind("<Leave>", lambda e: mouse_not_hover(self.delete_b, color=self.button_normal_color))
        self.delete_b.pack(side="left", padx=5)

        next_b = tk.Button(self.bottom_center, text="Next", image=next_icon, command=self.next_image,
                           background=self.button_normal_color, padx=10, pady=5, bd=0, cursor="hand2",
                           foreground=self.button_text_color, font="lucida 10 bold", compound="left",
                           activebackground=self.button_hover_color)
        next_b.bind("<Enter>", lambda e: mouse_hover(next_b, color=self.button_hover_color))
        next_b.bind("<Leave>", lambda e: mouse_not_hover(next_b, color=self.button_normal_color))
        next_b.pack(side="left", padx=5)

        exit_window = tk.Button(self.right_toolbar, image=power_off_icon, compound="left",
                                text="Exit", font="lucida 10 bold", foreground=self.button_text_color,
                                background="#e74c3c", command=self.exit_window, padx=10, pady=5, bd=0,
                                cursor="hand2", activebackground="#c0392b")
        exit_window.bind("<Enter>", lambda e: mouse_hover(exit_window, color="#c0392b"))
        exit_window.bind("<Leave>", lambda e: mouse_not_hover(exit_window, color="#e74c3c"))
        exit_window.pack(side="right", padx=5)

        self.crop_save = tk.Button(self.image_editor_window, image=save_icon, compound='left', text="Apply Crop",
                                   foreground=self.button_text_color, font="lucida 10 bold", background="#27ae60",
                                   command=self.crop_image, padx=10, pady=5, bd=0, cursor="hand2",
                                   activebackground="#229954")
        self.crop_save.bind("<Enter>", lambda e: mouse_hover(self.crop_save, color="#229954"))
        self.crop_save.bind("<Leave>", lambda e: mouse_not_hover(self.crop_save, color="#27ae60"))

        version_label = tk.Label(self.bottom_left, text="v 1.0", background=self.bottom_toolbar_color,
                                   foreground="#bdc3c7", font="lucida 9 bold")
        version_label.pack(side="left")

        self.status_bar = tk.Label(self.bottom_right, background=self.bottom_toolbar_color,
                                   foreground="#ecf0f1", font="lucida 10 bold")
        self.status_bar.pack(side="right")

        self.error_b = tk.Button(self.image_editor_window, text="It appears that we don't support this file format.",
                                 image=self.error_icon, compound="left", font="lucida 11 bold",
                                 background=self.button_normal_color, foreground=self.button_text_color, bd=0, padx=5)

        self.pencil_size = 2
        self.pencil_color = 'red'

        self.draw_toolbar = tk.Frame(self.image_editor_window, background=self.top_toolbar_color, height=60)
        self.draw_toolbar.pack_propagate(False)

        self.pencil_size_label = tk.Label(self.draw_toolbar, text="Size", font="lucida 10 bold",
                                          background=self.top_toolbar_color, foreground=self.button_text_color)
        self.pencil_size_label.pack(side="left", padx=5)

        self.pencil_size_scale = tk.Scale(self.draw_toolbar, from_=1, to=15, sliderrelief='flat',
                                          orient="horizontal", fg=self.button_text_color, highlightthickness=0,
                                          command=self.change_pencil_size, cursor="hand2",
                                          background=self.top_toolbar_color,
                                          troughcolor='#73B5FA', activebackground='#1065BF')
        self.pencil_size_scale.pack(side="left", padx=5)

        self.color_chooser_button = tk.Button(self.draw_toolbar, image=color_picker_icon, text="Color",
                                              font="lucida 10 bold", cursor="hand2", background=self.button_normal_color,
                                              foreground=self.button_text_color, bd=2, command=self.choose_color,
                                              compound="left", padx=10, pady=5, activebackground=self.button_hover_color,
                                              relief="raised")
        self.color_chooser_button.bind("<Enter>", lambda e: mouse_hover(self.color_chooser_button, color=self.button_hover_color))
        self.color_chooser_button.bind("<Leave>", lambda e: mouse_not_hover(self.color_chooser_button, color=self.button_normal_color))
        self.color_chooser_button.pack(side="left", padx=10)

        tk.Frame(self.draw_toolbar, width=2, background="#1a252f").pack(side="left", fill="y", padx=10)

        self.draw_cancel = tk.Button(self.draw_toolbar, text="Cancel",
                                     font="Arial 12 bold", cursor="hand2", background="white",
                                     foreground="#c0392b", bd=3, command=self.cancel_draw,
                                     padx=20, pady=8, activebackground="#fadbd8", relief="raised",
                                     highlightbackground="#c0392b")
        self.draw_cancel.bind("<Enter>", lambda e: mouse_hover(self.draw_cancel, color="#fadbd8"))
        self.draw_cancel.bind("<Leave>", lambda e: mouse_not_hover(self.draw_cancel, color="white"))
        self.draw_cancel.pack(side="left", padx=5)

        self.draw_save = tk.Button(self.draw_toolbar, text="Apply",
                                   font="Arial 12 bold", cursor="hand2", background="white",
                                   foreground="#2980b9", bd=3, command=self.image_after_draw,
                                   padx=20, pady=8, activebackground="#d4e6f1", relief="raised",
                                   highlightbackground="#2980b9")
        self.draw_save.bind("<Enter>", lambda e: mouse_hover(self.draw_save, color="#d4e6f1"))
        self.draw_save.bind("<Leave>", lambda e: mouse_not_hover(self.draw_save, color="white"))
        self.draw_save.pack(side="left", padx=5)

        self.img2 = None
        self.start_time = time.time()

        self.show_splash_screen()
        self.mainloop()

    def show_splash_screen(self):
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

    def change_pencil_size(self, size):
        self.pencil_size = int(size)

    def choose_color(self):
        color = colorchooser.askcolor(initialcolor='red')
        if color[0]:
            self.pencil_color = color[1]

    def open_image(self):
        file_object = filedialog.askopenfile(filetypes=(('jpg', '*.jpg'), ('png', '*.png'), ('jpeg', '*.jpeg')))
        if file_object:

            self.delete_b.configure(state="normal")

            filename = file_object.name
            directory = filename.replace(os.path.basename(filename), "")
            files_list = os.listdir(directory)

            self.image_paths = []
            for file in files_list:
                if '.jpg' in file or '.png' in file or '.JPG' in file or '.JPEG' in file or '.PNG' in file:
                    self.image_paths.append(os.path.join(directory, file))

            for i, image in enumerate(self.image_paths):
                if image == filename:
                    self.current_index = i
            self.show_image(image=self.image_paths[self.current_index])

    def resize_image(self, image):
        image.thumbnail((self.max_width, self.max_height))

        self.original_hash = imagehash.average_hash(image)

        self.current_resized_image_size = (image.size[0], image.size[1])
        return image

    def photo_image_object(self, image):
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

        if image_height < canvas_height:
            self.image_canvas.create_image(self.image_x_co, self.image_y_co, image=im, anchor="nw")
        else:
            self.image_canvas.create_image(self.image_x_co, 0, image=im, anchor="nw")

    def previous_image(self):
        if self.image_paths:
            self.save_b.configure(state="disable")

            if self.current_index != 0:
                self.current_index -= 1
            self.show_image(image=self.image_paths[self.current_index])

            self.delete_b.configure(state="normal")

    def next_image(self):
        if self.image_paths:
            self.save_b.configure(state="disable")

            if self.current_index != len(self.image_paths) - 1:
                self.current_index += 1
            self.show_image(image=self.image_paths[self.current_index])

            self.delete_b.configure(state="normal")

    def rotate(self):
        if self.original_image and not self.error:
            self.modified_img_resized = self.image_copy_resized.rotate(-self.degree, expand=True)
            self.image_copy_resized = self.modified_img_resized

            self.modified_img = self.image_copy.rotate(-self.degree, expand=True)

            self.image_copy = self.modified_img
            self.image_copy_resized = self.modified_img_resized

            self.compare_images()

            self.current_resized_image_size = self.modified_img_resized.size

            im = ImageTk.PhotoImage(self.modified_img_resized)
            self.show_image(modified=im)

    def mirror(self):
        if self.original_image and not self.error:
            if not self.mirrored:
                self.modified_img = self.image_copy.transpose(PIL.Image.FLIP_LEFT_RIGHT)
                self.modified_img_resized = self.image_copy_resized.transpose(PIL.Image.FLIP_LEFT_RIGHT)
                self.mirrored = True
            else:
                self.modified_img = self.modified_img.transpose(PIL.Image.FLIP_LEFT_RIGHT)
                self.modified_img_resized = self.modified_img_resized.transpose(PIL.Image.FLIP_LEFT_RIGHT)
                self.mirrored = False

            self.image_copy = self.modified_img
            self.image_copy_resized = self.modified_img_resized

            self.compare_images()

            im = ImageTk.PhotoImage(self.modified_img_resized)
            self.show_image(modified=im)

    def get_mouse_pos(self, event):
        if not self.draw_active and self.crop_active:
            if self.rect:
                self.rectangles = []
                self.image_canvas.delete(self.rect)

            self.rect = self.image_canvas.create_rectangle(0, 0, 0, 0, outline="black", width=3)

        self.point_x, self.point_y = event.x, event.y

    def button_release(self, event):
        if self.crop_active:
            self.crop_save.pack(side="left", padx=10, in_=self.center_toolbar)

    def activate_draw(self):
        if self.original_image and not self.error:
            if not self.draw_active:

                self.image_before_draw = Image.new('RGB', size=self.current_image_size)
                self.image_before_draw.paste(self.image_copy, (0, 0))

                self.image_canvas.configure(cursor='pencil')
                self.draw_b.configure(image=self.checked_icon)

                self.draw_toolbar.pack(after=self.top_toolbar, fill="x")

                self.crop_b.configure(state="disabled")
                self.adjust_b.configure(state="disabled")
                self.filter_b.configure(state="disabled")

                print("draw activated..")
                self.draw_active = True
            else:
                if self.lines_drawn:
                    for line in self.lines_drawn:
                        self.image_canvas.delete(line)
                    self.lines_drawn = []
                    self.image_before_draw = None
                    self.image_before_draw = self.image_copy

                self.image_canvas.configure(cursor='arrow')
                self.draw_b.configure(image=self.unchecked_icon)
                print("draw deactivated..")
                self.draw_active = False

                self.draw_toolbar.pack_forget()

                self.crop_b.configure(state="normal")
                self.adjust_b.configure(state="normal")
                self.filter_b.configure(state="normal")

    def activate_crop(self):
        if self.original_image and not self.error:

            if self.draw_active:
                self.activate_draw()

            if not self.crop_active:
                self.crop_b.configure(image=self.checked_icon)
                self.image_canvas.configure(cursor='plus')
                self.crop_active = True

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

                self.draw_b.configure(state="normal")
                self.adjust_b.configure(state="normal")
                self.filter_b.configure(state="normal")

    def draw_crop(self, event):
        if self.crop_active:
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

        elif self.draw_active:
            image_width, image_height = self.current_resized_image_size[0], self.current_resized_image_size[1]
            x_co_1 = self.image_x_co
            x_co_2 = self.image_x_co + image_width
            y_co_1 = self.image_y_co
            y_co_2 = self.image_y_co + image_height

            if x_co_2 > self.point_x > x_co_1 and y_co_1 < self.point_y < y_co_2:
                if x_co_2 > event.x > x_co_1 and y_co_1 < event.y < y_co_2:
                    lines = self.image_canvas.create_line(self.point_x, self.point_y, event.x, event.y,
                                                          fill=self.pencil_color, width=self.pencil_size)

                    # create line image and calculating x ,y coordinates as per original image size since
                    # here self.point_x - self.image_x_co and all are with respect to the resized image
                    x_co_1, y_co_1, x_co_2, y_co2 = ((self.point_x - self.image_x_co) * self.current_image_size[0])/self.current_resized_image_size[0], ((self.point_y - self.image_y_co)*self.current_image_size[1])/self.current_resized_image_size[1], ((event.x - self.image_x_co)*self.current_image_size[0])/self.current_resized_image_size[0], ((event.y - self.image_y_co)*self.current_image_size[1])/self.current_resized_image_size[1]

                    img = ImageDraw.Draw(self.image_before_draw)
                    img.line([(x_co_1, y_co_1), (x_co_2, y_co2)], fill=self.pencil_color, width=self.pencil_size + 1)

                    self.lines_drawn.append(lines)
                    self.point_x, self.point_y = event.x, event.y

    def crop_image(self):
        if self.rectangles:
            x_co_1, y_co_1, x_co_2, y_co2 = ((self.point_x - self.image_x_co) * self.current_image_size[0])/self.current_resized_image_size[0], ((self.point_y - self.image_y_co) * self.current_image_size[1]) / self.current_resized_image_size[1], ((self.event_x - self.image_x_co) * self.current_image_size[0]) / self.current_resized_image_size[0], ((self.event_y - self.image_y_co) * self.current_image_size[1]) / self.current_resized_image_size[1]

            self.image_copy = self.image_copy.crop((int(x_co_1), int(y_co_1), int(x_co_2), int(y_co2)))
            self.image_copy_resized = self.image_copy_resized.crop((
                int(self.point_x - self.image_x_co),
                int(self.point_y - self.image_y_co),
                int(self.event_x - self.image_x_co),
                int(self.event_y - self.image_y_co)
            ))

            self.current_image_size = self.image_copy.size
            self.current_resized_image_size = self.image_copy_resized.size

            self.image_canvas.delete(self.rect)
            self.rect = None
            self.rectangles = []

            self.crop_save.pack_forget()

            im = ImageTk.PhotoImage(self.image_copy_resized)
            self.show_image(modified=im)

            self.save_b.configure(state="normal")

            self.crop_b.configure(image=self.unchecked_icon)
            self.image_canvas.configure(cursor='arrow')
            self.crop_active = False

            self.draw_b.configure(state="normal")
            self.adjust_b.configure(state="normal")
            self.filter_b.configure(state="normal")
        else:
            messagebox.showinfo(title="Can't crop !", message="Please select the portion of the image,"
                                                              " you want to crop")

    def image_after_draw(self):
        if self.lines_drawn:
            self.image_copy = self.image_before_draw.copy()
            
            self.image_copy_resized = self.image_copy.resize(self.current_resized_image_size, Image.Resampling.LANCZOS)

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

            im = ImageTk.PhotoImage(self.image_copy_resized)
            self.show_image(modified=im)

            self.save_b.configure(state="normal")
        else:
            messagebox.showinfo(title='Cannot apply!', message='You have not drawn anything on the image.')

    def cancel_draw(self):
        if self.lines_drawn:
            for line in self.lines_drawn:
                self.image_canvas.delete(line)
            self.lines_drawn = []
            self.image_before_draw = None

        self.draw_toolbar.pack_forget()

        self.image_canvas.configure(cursor='arrow')
        self.draw_b.configure(image=self.unchecked_icon)
        self.draw_active = False

        self.crop_b.configure(state="normal")
        self.adjust_b.configure(state="normal")
        self.filter_b.configure(state="normal")

    def save(self):
        image_path_object = filedialog.asksaveasfile(defaultextension='.jpg')

        if image_path_object:
            image_path = image_path_object.name
            if self.draw_active:
                if self.lines_drawn:
                    self.image_copy = self.image_before_draw.copy()
                    self.image_copy_resized = self.image_copy.resize(self.current_resized_image_size, Image.Resampling.LANCZOS)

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

            if self.crop_active:
                self.image_canvas.delete(self.rect)

                self.activate_crop()

            self.image_copy.save(image_path)
            self.image_paths.insert(self.current_index + 1, image_path)
            self.current_index += 1
            self.show_image(image=image_path)

        self.delete_b.configure(state="normal")
        self.save_b.configure(state="disable")

    def reset(self):
        if self.original_image and not self.error:
            if self.draw_active:
                for line in self.lines_drawn:
                    self.image_canvas.delete(line)
                    self.lines_drawn = []
                self.image_before_draw = self.image_copy
            else:
                current_original_image = self.image_paths[self.current_index]
                self.show_image(image=current_original_image)

            self.delete_b.configure(state="normal")
            self.save_b.configure(state="disable")

    def open_adjustment_window(self):
        if self.original_image and not self.error:
            self.delete_b.configure(state="disable")
            Adjustments(self, self.image_copy, self.modified_img, self.image_copy_resized, self.modified_img_resized)

    def open_filter_window(self):
        if self.original_image and not self.error:
            self.delete_b.configure(state="disable")
            Filters(self, self.image_copy, self.modified_img, self.image_copy_resized, self.modified_img_resized)

    def delete(self):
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
        if self.original_hash != imagehash.average_hash(self.image_copy_resized):
            self.save_b.configure(state="normal")
        else:
            self.save_b.configure(state='disable')

    def exit_window(self):
        self.destroy()


def mouse_not_hover(button, color=None):
    if not color:
        color = 'black'
    button.configure(bg=color)


def mouse_hover(button, color=None):
    if not color:
        color = '#473f3f'
    button.configure(bg=color)


class Adjustments(tk.Toplevel):
    def __init__(self, parent, image_copy, modified_img, image_copy_resized, modified_img_resized):
        super().__init__(parent)

        self.parent = parent
        self.configure(background="#ffffff")
        self.geometry("400x400+600+200")
        self.title("Adjustments")
        self.transient(parent)
        self.grab_set()

        self.image_copy = image_copy
        self.modified_img = modified_img

        self.image_copy_resized = image_copy_resized
        self.modified_img_resized = modified_img_resized

        self.modifications = {'contrast': 1.0, 'sharpness': 1.0, 'brightness': 1.0}

        background_color1 = '#ffffff'
        title_color = '#0984e3'
        text_color = '#2d3436'
        button_bg_cancel = 'white'
        button_bg_apply = 'white'
        button_fg_cancel = '#c0392b'
        button_fg_apply = '#2980b9'
        button_border_color_cancel = '#c0392b'
        button_border_color_apply = '#2980b9'
        button_font = "Arial 12 bold"

        f1 = tk.Frame(self, background=background_color1)
        f1.pack(fill="both", expand=True, padx=15, pady=15)

        title_label = tk.Label(f1, text="Adjustments", background=title_color, foreground='white',
                              font="lucida 12 bold", pady=8)
        title_label.pack(fill="x")

        controls_frame = tk.Frame(f1, background=background_color1)
        controls_frame.pack(fill="both", expand=True, pady=15)

        contrast_frame = tk.Frame(controls_frame, background=background_color1)
        contrast_frame.pack(fill="x", pady=8)
        contrast_l = tk.Label(contrast_frame, text="Contrast", font="lucida 10 bold", background=background_color1,
                              foreground=text_color, width=10, anchor="w")
        contrast_l.pack(side="left", padx=5)
        self.contrast_b = tk.Scale(contrast_frame, from_=0, to=100, sliderrelief='raised',
                                   command=lambda e: self.adjust(e, 'contrast'),
                                   orient="horizontal", highlightthickness=1, background=background_color1, fg=text_color,
                                   troughcolor='#dfe6e9', activebackground='#74b9ff', length=200, bd=2)
        self.contrast_b.set(50)
        self.contrast_b.pack(side="left", padx=5)

        sharpness_frame = tk.Frame(controls_frame, background=background_color1)
        sharpness_frame.pack(fill="x", pady=8)
        sharpness_l = tk.Label(sharpness_frame, text="Sharpness", font="lucida 10 bold", background=background_color1,
                               foreground=text_color, width=10, anchor="w")
        sharpness_l.pack(side="left", padx=5)
        self.sharpness_b = tk.Scale(sharpness_frame, from_=0, to=100, sliderrelief='raised',
                                    command=lambda e: self.adjust(e, 'sharpness'),
                                    orient="horizontal", highlightthickness=1, background=background_color1, fg=text_color,
                                    troughcolor='#dfe6e9', activebackground='#74b9ff', length=200, bd=2)
        self.sharpness_b.set(50)
        self.sharpness_b.pack(side="left", padx=5)

        brightness_frame = tk.Frame(controls_frame, background=background_color1)
        brightness_frame.pack(fill="x", pady=8)
        brightness_l = tk.Label(brightness_frame, text="Brightness", font="lucida 10 bold", background=background_color1,
                                foreground=text_color, width=10, anchor="w")
        brightness_l.pack(side="left", padx=5)
        self.brightness_b = tk.Scale(brightness_frame, from_=0, to=100, sliderrelief='raised',
                                     command=lambda e: self.adjust(e, 'brightness'),
                                     orient="horizontal", highlightthickness=1, background=background_color1,
                                     fg=text_color,
                                     troughcolor='#dfe6e9', activebackground='#74b9ff', length=200, bd=2)
        self.brightness_b.set(50)
        self.brightness_b.pack(side="left", padx=5)

        buttons_frame = tk.Frame(f1, background=background_color1)
        buttons_frame.pack(fill="x", pady=15)

        cancel_b = tk.Button(buttons_frame, text="Cancel", command=self.cancel, relief="raised", background=button_bg_cancel,
                             foreground=button_fg_cancel, font=button_font, cursor="hand2", padx=30, pady=10,
                             activebackground='#fadbd8', bd=3, highlightbackground=button_border_color_cancel)
        cancel_b.bind("<Enter>", lambda e: mouse_hover(cancel_b, color='#fadbd8'))
        cancel_b.bind("<Leave>", lambda e: mouse_not_hover(cancel_b, color=button_bg_cancel))
        cancel_b.pack(side="left", padx=30, expand=True)

        apply_b = tk.Button(buttons_frame, text="Apply", command=self.apply, relief="raised", background=button_bg_apply,
                            foreground=button_fg_apply,
                            font=button_font, padx=30, pady=10, cursor="hand2", activebackground='#d4e6f1', bd=3,
                            highlightbackground=button_border_color_apply)
        apply_b.bind("<Enter>", lambda e: mouse_hover(apply_b, color='#d4e6f1'))
        apply_b.bind("<Leave>", lambda e: mouse_not_hover(apply_b, color=button_bg_apply))
        apply_b.pack(side="left", padx=30, expand=True)

    def adjust(self, e, changes):
        im2 = self.image_copy
        im2_resized = self.image_copy_resized

        if 'original_image':
            if self.modifications:
                for modification in self.modifications.copy():

                    if changes == 'sharpness' and modification == 'sharpness':
                        del self.modifications[modification]

                    elif changes == 'contrast' and modification == 'contrast':
                        del self.modifications[modification]

                    elif changes == 'brightness' and modification == 'brightness':
                        del self.modifications[modification]

                    else:
                        property_ = modification
                        value = self.modifications[property_]

                        if property_ == 'sharpness':

                            enhancer = ImageEnhance.Sharpness(im2)
                            self.modified_img = enhancer.enhance(value)

                            enhancer = ImageEnhance.Sharpness(im2_resized)
                            self.modified_img_resized = enhancer.enhance(value)

                            im = ImageTk.PhotoImage(self.modified_img_resized)
                            self.parent.show_image(modified=im)

                            im2 = self.modified_img
                            im2_resized = self.modified_img_resized

                        elif property_ == 'contrast':

                            enhancer = ImageEnhance.Contrast(im2)
                            self.modified_img = enhancer.enhance(value)

                            enhancer = ImageEnhance.Contrast(im2_resized)
                            self.modified_img_resized = enhancer.enhance(value)

                            im = ImageTk.PhotoImage(self.modified_img_resized)
                            self.parent.show_image(modified=im)

                            im2 = self.modified_img
                            im2_resized = self.modified_img_resized

                        elif property_ == 'brightness':

                            enhancer = ImageEnhance.Brightness(im2)
                            self.modified_img = enhancer.enhance(value)

                            enhancer = ImageEnhance.Brightness(im2_resized)
                            self.modified_img_resized = enhancer.enhance(value)

                            im = ImageTk.PhotoImage(self.modified_img_resized)
                            self.parent.show_image(modified=im)

                            im2 = self.modified_img
                            im2_resized = self.modified_img_resized

                if changes == 'sharpness':
                    self.modifications['sharpness'] = int(e) / 50.0 * 3.0

                    enhancer = ImageEnhance.Sharpness(self.modified_img)
                    self.modified_img = enhancer.enhance(int(e) / 50.0 * 3.0)

                    enhancer = ImageEnhance.Sharpness(self.modified_img_resized)
                    self.modified_img_resized = enhancer.enhance(int(e) / 50.0 * 3.0)

                    im = ImageTk.PhotoImage(self.modified_img_resized)
                    self.parent.show_image(modified=im)

                elif changes == 'contrast':
                    self.modifications['contrast'] = int(e) / 50.0

                    enhancer = ImageEnhance.Contrast(self.modified_img)
                    self.modified_img = enhancer.enhance(int(e) / 50.0)

                    enhancer = ImageEnhance.Contrast(self.modified_img_resized)
                    self.modified_img_resized = enhancer.enhance(int(e) / 50.0)

                    im = ImageTk.PhotoImage(self.modified_img_resized)
                    self.parent.show_image(modified=im)

                elif changes == 'brightness':
                    self.modifications['brightness'] = int(e) / 50.0

                    enhancer = ImageEnhance.Brightness(self.modified_img)
                    self.modified_img = enhancer.enhance(int(e) / 50.0)

                    enhancer = ImageEnhance.Brightness(self.modified_img_resized)
                    self.modified_img_resized = enhancer.enhance(int(e) / 50.0)

                    im = ImageTk.PhotoImage(self.modified_img_resized)
                    self.parent.show_image(modified=im)

    def cancel(self):
        self.grab_release()

        im = ImageTk.PhotoImage(self.image_copy_resized)
        self.parent.show_image(modified=im)
        self.destroy()

    def apply(self):
        self.modifications = {'contrast': 1.0, 'sharpness': 1.0, 'brightness': 1.0}
        self.grab_release()

        for i in (self.brightness_b, self.contrast_b, self.sharpness_b):
            if i.get() != 50:
                self.parent.save_b.configure(state="normal")
                break

        self.parent.image_copy = self.modified_img
        self.parent.image_copy_resized = self.modified_img_resized

        im = ImageTk.PhotoImage(self.parent.image_copy_resized)
        self.parent.show_image(modified=im)
        self.destroy()


class Filters(tk.Toplevel):
    def __init__(self, parent, image_copy, modified_img, image_copy_resized, modified_img_resized):
        super().__init__(parent)

        self.configure(background="#ffffff")
        self.geometry("350x550+700+200")
        self.title("Filters")
        self.transient(parent)
        self.grab_set()
        self.filter_ = None
        self.filter_intensity = 50
        self.full_filter_img = None
        self.full_filter_img_resized = None
        self.current_filter_button = None
        self.filter_buttons = {}

        self.parent = parent

        self.image_copy = image_copy
        self.modified_img = modified_img

        self.image_copy_resized = image_copy_resized
        self.modified_img_resized = modified_img_resized

        background_color1 = '#ffffff'
        title_color = '#0984e3'
        text_color = '#2d3436'
        button_normal_color = '#dfe6e9'
        button_hover_color = '#b2bec3'
        button_bg_cancel = 'white'
        button_bg_apply = 'white'
        button_fg_cancel = '#c0392b'
        button_fg_apply = '#2980b9'
        button_border_color_cancel = '#c0392b'
        button_border_color_apply = '#2980b9'
        button_font = "Arial 12 bold"

        f1 = tk.Frame(self, background=background_color1)
        f1.pack(fill="both", expand=True, padx=15, pady=15)

        title_label = tk.Label(f1, text="Filters", background=title_color, foreground='white',
                              font="lucida 12 bold", pady=8)
        title_label.pack(fill="x")

        filters_frame = tk.Frame(f1, background=background_color1)
        filters_frame.pack(fill="both", expand=True, pady=15)

        emboss_b = tk.Button(filters_frame, text="Emboss", font="lucida 10 bold", command=lambda: self.filters(emboss_b),
                             foreground=text_color, background=button_normal_color, padx=20, pady=8,
                             cursor="hand2", relief="raised", activebackground=button_hover_color, bd=2)
        emboss_b.bind("<Enter>", lambda e: mouse_hover(emboss_b, color=button_hover_color))
        emboss_b.bind("<Leave>", lambda e: self.on_filter_button_leave(emboss_b))
        emboss_b.pack(fill="x", pady=5)
        self.filter_buttons['emboss'] = emboss_b

        grey_b = tk.Button(filters_frame, text="Grey", font="lucida 10 bold", command=lambda: self.filters(grey_b),
                           foreground=text_color, background=button_normal_color, padx=20, pady=8,
                           cursor="hand2", relief="raised", activebackground=button_hover_color, bd=2)
        grey_b.bind("<Enter>", lambda e: mouse_hover(grey_b, color=button_hover_color))
        grey_b.bind("<Leave>", lambda e: self.on_filter_button_leave(grey_b))
        grey_b.pack(fill="x", pady=5)
        self.filter_buttons['grey'] = grey_b

        negative_b = tk.Button(filters_frame, text="Negative", font="lucida 10 bold",
                               command=lambda: self.filters(negative_b), foreground=text_color,
                               background=button_normal_color, padx=20, pady=8,
                               cursor="hand2", relief="raised", activebackground=button_hover_color, bd=2)
        negative_b.bind("<Enter>", lambda e: mouse_hover(negative_b, color=button_hover_color))
        negative_b.bind("<Leave>", lambda e: self.on_filter_button_leave(negative_b))
        negative_b.pack(fill="x", pady=5)
        self.filter_buttons['negative'] = negative_b

        blur_b = tk.Button(filters_frame, text="Gaussian Blur", font="lucida 10 bold",
                           command=lambda: self.filters(blur_b), foreground=text_color,
                           background=button_normal_color, padx=20, pady=8,
                           cursor="hand2", relief="raised", activebackground=button_hover_color, bd=2)
        blur_b.bind("<Enter>", lambda e: mouse_hover(blur_b, color=button_hover_color))
        blur_b.bind("<Leave>", lambda e: self.on_filter_button_leave(blur_b))
        blur_b.pack(fill="x", pady=5)
        self.filter_buttons['gaussian blur'] = blur_b

        intensity_frame = tk.Frame(f1, background=background_color1)
        intensity_frame.pack(fill="x", pady=10)

        intensity_header = tk.Frame(intensity_frame, background=background_color1)
        intensity_header.pack(fill="x")

        intensity_label = tk.Label(intensity_header, text="Intensity", font="lucida 10 bold", 
                                    background=background_color1, foreground=text_color)
        intensity_label.pack(side="left", padx=5)

        self.intensity_value_label = tk.Label(intensity_header, text="50%", font="lucida 10 bold", 
                                               background=background_color1, foreground=text_color)
        self.intensity_value_label.pack(side="right", padx=5)

        self.intensity_scale = tk.Scale(intensity_frame, from_=0, to=100, sliderrelief='raised',
                                         command=self.adjust_intensity,
                                         orient="horizontal", highlightthickness=1, 
                                         background=background_color1, fg=text_color,
                                         troughcolor='#dfe6e9', activebackground='#74b9ff', 
                                         length=280, bd=2, state='disabled', showvalue=False)
        self.intensity_scale.set(50)
        self.intensity_scale.pack(fill="x", padx=5, pady=5)

        clear_frame = tk.Frame(f1, background=background_color1)
        clear_frame.pack(fill="x", pady=5)

        clear_b = tk.Button(clear_frame, text="Clear Filter", font="lucida 10 bold",
                            command=self.clear_filter, foreground=button_fg_cancel,
                            background=button_bg_cancel, padx=20, pady=8,
                            cursor="hand2", relief="raised", activebackground='#fadbd8', bd=3,
                            highlightbackground=button_border_color_cancel)
        clear_b.bind("<Enter>", lambda e: mouse_hover(clear_b, color='#fadbd8'))
        clear_b.bind("<Leave>", lambda e: mouse_not_hover(clear_b, color=button_bg_cancel))
        clear_b.pack(fill="x", pady=5)

        buttons_frame = tk.Frame(f1, background=background_color1)
        buttons_frame.pack(fill="x", pady=15)

        cancel_b = tk.Button(buttons_frame, text="Cancel", command=self.cancel, background=button_bg_cancel,
                             foreground=button_fg_cancel, font=button_font, cursor="hand2",
                             padx=25, pady=10, relief="raised", activebackground='#fadbd8', bd=3,
                             highlightbackground=button_border_color_cancel)
        cancel_b.bind("<Enter>", lambda e: mouse_hover(cancel_b, color='#fadbd8'))
        cancel_b.bind("<Leave>", lambda e: mouse_not_hover(cancel_b, color=button_bg_cancel))
        cancel_b.pack(side="left", expand=True)

        apply_b = tk.Button(buttons_frame, text="Apply", command=self.apply, background=button_bg_apply,
                            foreground=button_fg_apply, font=button_font, padx=25, pady=10,
                            cursor="hand2", relief="raised", activebackground='#d4e6f1', bd=3,
                            highlightbackground=button_border_color_apply)
        apply_b.bind("<Enter>", lambda e: mouse_hover(apply_b, color='#d4e6f1'))
        apply_b.bind("<Leave>", lambda e: mouse_not_hover(apply_b, color=button_bg_apply))
        apply_b.pack(side="left", expand=True)

    def filters(self, button):
        if self.current_filter_button is not None:
            self.current_filter_button.configure(highlightbackground='#dfe6e9', relief='raised')
        
        self.filter_ = button['text'].lower()
        self.current_filter_button = button
        self.filter_intensity = 50
        
        button.configure(highlightbackground='#74b9ff', relief='sunken')

        self.intensity_scale.configure(state='normal')
        self.intensity_scale.set(50)

        if self.filter_ == 'emboss':
            self.full_filter_img = self.image_copy.filter(ImageFilter.EMBOSS)
            self.full_filter_img_resized = self.image_copy_resized.filter(ImageFilter.EMBOSS)

        elif self.filter_ == 'negative':
            self.full_filter_img = ImageOps.invert(self.image_copy.convert('RGB'))
            self.full_filter_img_resized = ImageOps.invert(self.image_copy_resized.convert('RGB'))

        elif self.filter_ == 'grey':
            self.full_filter_img = ImageOps.grayscale(self.image_copy)
            self.full_filter_img_resized = ImageOps.grayscale(self.image_copy_resized)

        elif self.filter_ == 'gaussian blur':
            self.full_filter_img = self.image_copy.filter(ImageFilter.GaussianBlur)
            self.full_filter_img_resized = self.image_copy_resized.filter(ImageFilter.GaussianBlur)

        self.apply_filter_with_intensity()

    def apply_filter_with_intensity(self):
        if self.full_filter_img is None or self.full_filter_img_resized is None:
            return

        intensity = self.filter_intensity
        self.intensity_value_label.configure(text=f"{intensity}%")

        if intensity == 0:
            self.modified_img = self.image_copy
            self.modified_img_resized = self.image_copy_resized
        elif intensity == 100:
            self.modified_img = self.full_filter_img
            self.modified_img_resized = self.full_filter_img_resized
        else:
            alpha = intensity / 100.0
            
            original_img_rgb = self.image_copy.convert('RGB')
            filtered_img_rgb = self.full_filter_img.convert('RGB')
            
            original_img_resized_rgb = self.image_copy_resized.convert('RGB')
            filtered_img_resized_rgb = self.full_filter_img_resized.convert('RGB')
            
            self.modified_img = Image.blend(original_img_rgb, filtered_img_rgb, alpha)
            self.modified_img_resized = Image.blend(original_img_resized_rgb, filtered_img_resized_rgb, alpha)

        im = ImageTk.PhotoImage(self.modified_img_resized)
        self.parent.show_image(modified=im)

    def adjust_intensity(self, value):
        if self.full_filter_img is not None:
            self.filter_intensity = int(value)
            self.apply_filter_with_intensity()

    def clear_filter(self):
        self.filter_ = None
        self.full_filter_img = None
        self.full_filter_img_resized = None
        self.filter_intensity = 50
        
        if self.current_filter_button is not None:
            self.current_filter_button.configure(highlightbackground='#dfe6e9', relief='raised')
            self.current_filter_button = None
        
        self.intensity_scale.set(50)
        self.intensity_scale.configure(state='disabled')
        self.intensity_value_label.configure(text="50%")
        
        self.modified_img = self.image_copy
        self.modified_img_resized = self.image_copy_resized
        
        im = ImageTk.PhotoImage(self.image_copy_resized)
        self.parent.show_image(modified=im)
    
    def on_filter_button_leave(self, button):
        if self.current_filter_button == button:
            button.configure(highlightbackground='#74b9ff')
        else:
            button.configure(highlightbackground='#dfe6e9')

    def cancel(self):
        self.grab_release()

        im = ImageTk.PhotoImage(self.image_copy_resized)
        self.parent.show_image(modified=im)
        self.destroy()

    def apply(self):
        self.grab_release()

        self.parent.image_copy = self.modified_img

        self.parent.image_copy_resized = self.modified_img_resized
        if self.filter_:
            self.parent.save_b.configure(state="normal")

        im = ImageTk.PhotoImage(self.parent.image_copy_resized)
        self.parent.show_image(modified=im)
        self.destroy()


start = ImageEditor()
