import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import numpy as np
import blend_modes
import os
from datetime import datetime
import json

# Function to change the image size
def changeImageSize(maxWidth, maxHeight, image):
    widthRatio = maxWidth / image.size[0]
    heightRatio = maxHeight / image.size[1]
    newWidth = int(widthRatio * image.size[0])
    newHeight = int(heightRatio * image.size[1])
    newImage = image.resize((newWidth, newHeight))
    return newImage

# Function to blend images for preview (small size)
def blend_images_preview(bg_img, fg_img, mode_func, opacity):
    # Ensure both images are RGBA and same size
    bg_img = bg_img.convert('RGBA')
    fg_img = fg_img.convert('RGBA')

    # Resize fg to match bg size
    if bg_img.size != fg_img.size:
        fg_img = fg_img.resize(bg_img.size, Image.LANCZOS)

    bg_array = np.array(bg_img)
    fg_array = np.array(fg_img)

    bg_float = bg_array.astype(float)
    fg_float = fg_array.astype(float)

    blended_float = mode_func(bg_float, fg_float, opacity)
    blended = np.uint8(blended_float)
    blended_img = Image.fromarray(blended)

    return blended_img

# Function to blend images
def blend_images(bg_path, fg_path, mode_func, opacity, width, height):
    # Load background image
    background_img_raw = Image.open(bg_path).convert('RGBA')
    background_img_raw = changeImageSize(width, height, background_img_raw)

    background_img = np.array(background_img_raw)
    background_img_float = background_img.astype(float)

    # Load foreground image
    foreground_img_raw = Image.open(fg_path).convert('RGBA')
    foreground_img_raw = changeImageSize(width, height, foreground_img_raw)

    foreground_img = np.array(foreground_img_raw)
    foreground_img_float = foreground_img.astype(float)

    # Blend
    blended_img_float = mode_func(background_img_float, foreground_img_float, opacity)

    # Convert back to PIL
    blended_img = np.uint8(blended_img_float)
    blended_img_raw = Image.fromarray(blended_img)

    return blended_img_raw

# Tooltip Class
class CreateToolTip(object):
    def __init__(self, widget, text='widget info'):
        self.waittime = 500     # milliseconds
        self.wraplength = 250   # pixels
        self.widget = widget
        self.text = text
        self.widget.bind("<Enter>", self.enter)
        self.widget.bind("<Leave>", self.leave)
        self.widget.bind("<ButtonPress>", self.leave)
        self.id = None
        self.tw = None

    def enter(self, event=None):
        self.schedule()

    def leave(self, event=None):
        self.unschedule()
        self.hidetip()

    def schedule(self):
        self.unschedule()
        self.id = self.widget.after(self.waittime, self.showtip)

    def unschedule(self):
        id = self.id
        self.id = None
        if id:
            self.widget.after_cancel(id)

    def showtip(self, event=None):
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 1
        self.tw = tk.Toplevel(self.widget)
        self.tw.wm_overrideredirect(True)
        self.tw.wm_geometry("+%d+%d" % (x, y))
        label = tk.Label(self.tw, text=self.text, justify='left',
                       background="#ffffe0", relief='solid', borderwidth=1,
                       wraplength = self.wraplength,
                       font=("tahoma", "8", "normal"))
        label.pack(ipadx=1)

    def hidetip(self):
        tw = self.tw
        self.tw= None
        if tw:
            tw.destroy()

    def update_text(self, text):
        self.text = text

# GUI Class
class BlendGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Blender")
        self.root.geometry("1200x700")

        self.bg_path = None
        self.fg_path = None
        self.bg_img_orig = None
        self.fg_img_orig = None
        self.bg_photo = None
        self.fg_photo = None
        self.blended_photo = None
        self.output_dir = "out"

        # Menu Bar
        menubar = tk.Menu(root)
        root.config(menu=menubar)

        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)

        # Main layout with three panels
        main_pane = ttk.PanedWindow(root, orient=tk.HORIZONTAL)
        main_pane.pack(fill=tk.BOTH, expand=True)

        # Left Panel for Controls
        left_frame = ttk.Frame(main_pane, padding=10)
        main_pane.add(left_frame, weight=1)

        # Middle Panel for BG and FG Previews
        middle_frame = ttk.Frame(main_pane, padding=10)
        main_pane.add(middle_frame, weight=1)

        # Right Panel for Blended Preview
        right_frame = ttk.Frame(main_pane, padding=10)
        main_pane.add(right_frame, weight=1)

        # Controls
        # Mindestbreite für das linke Panel durch Grid-Konfiguration
        left_frame.grid_columnconfigure(1, weight=1, minsize=250)

        tk.Label(left_frame, text="Background Image:").grid(row=0, column=0, sticky='w')
        self.bg_label = tk.Label(left_frame, text="No file selected")
        self.bg_label.grid(row=0, column=1, sticky='w')
        tk.Button(left_frame, text="Browse", command=self.select_bg).grid(row=0, column=2, padx=(8, 0))

        tk.Label(left_frame, text="Foreground Image:").grid(row=1, column=0, sticky='w')
        self.fg_label = tk.Label(left_frame, text="No file selected")
        self.fg_label.grid(row=1, column=1, sticky='w')
        tk.Button(left_frame, text="Browse", command=self.select_fg).grid(row=1, column=2, padx=(8, 0))

        tk.Label(left_frame, text="Blend Mode:").grid(row=2, column=0, sticky='w')
        self.modes = {
            'Soft Light': blend_modes.soft_light,
            'Lighten Only': blend_modes.lighten_only,
            'Dodge': blend_modes.dodge,
            'Addition': blend_modes.addition,
            'Darken Only': blend_modes.darken_only,
            'Multiply': blend_modes.multiply,
            'Hard Light': blend_modes.hard_light,
            'Difference': blend_modes.difference,
            'Subtract': blend_modes.subtract,
            'Grain Extract': blend_modes.grain_extract,
            'Grain Merge': blend_modes.grain_merge,
            'Divide': blend_modes.divide,
            'Overlay': blend_modes.overlay,
            'Normal': blend_modes.normal
        }
        self.mode_var = tk.StringVar(value='Soft Light')
        self.mode_menu = ttk.Combobox(left_frame, textvariable=self.mode_var, values=list(self.modes.keys()))
        self.mode_menu.grid(row=2, column=1, columnspan=2, sticky='ew')
        self.mode_menu.bind('<<ComboboxSelected>>', self._on_param_change)

        self.mode_descriptions = {
            'Soft Light': 'Lightens or darkens depending on the blend color. Similar to shining a diffused spotlight.',
            'Lighten Only': 'Selects the lighter of the two pixel values from both layers.',
            'Dodge': 'Brightens the background to reflect the blend color.',
            'Addition': 'Adds pixel values. Results in a brighter image.',
            'Darken Only': 'Selects the darker of the two pixel values from both layers.',
            'Multiply': 'Multiplies the pixel values. Result is always darker.',
            'Hard Light': 'Multiplies or screens, depending on the blend color.',
            'Difference': 'Subtracts the darker color from the lighter one. Shows color differences.',
            'Subtract': 'Subtracts the blend color from the base color.',
            'Grain Extract': 'Subtracts base from blend and adds 128.',
            'Grain Merge': 'Adds colors and subtracts 128.',
            'Divide': 'Divides base color by blend color.',
            'Overlay': 'Multiplies or screens, depending on the base color. Preserves highlights and shadows.',
            'Normal': 'Standard blending. Foreground covers background based on opacity.'
        }
        self.mode_tooltip = CreateToolTip(self.mode_menu, self.mode_descriptions.get(self.mode_var.get(), ""))

        tk.Label(left_frame, text="Opacity:").grid(row=3, column=0, sticky='w')
        self.opacity_var = tk.DoubleVar(value=0.5)
        self.opacity_scale = tk.Scale(left_frame, from_=0.0, to=1.0, resolution=0.01, orient=tk.HORIZONTAL, variable=self.opacity_var)
        self.opacity_scale.grid(row=3, column=1, columnspan=2, sticky='ew')
        self.opacity_scale.bind('<ButtonRelease-1>', self._on_param_change)

        tk.Label(left_frame, text="Output Size:").grid(row=4, column=0, sticky='w')
        self.size_preset_var = tk.StringVar(value='Custom')
        self.size_presets = [
            'Custom',
            'A4 (210×297 mm)',
            'A3 (297×420 mm)',
            '4:3',
            '3:2',
            '1:1'
        ]
        self.size_preset_menu = ttk.Combobox(left_frame, textvariable=self.size_preset_var, values=self.size_presets, state='readonly')
        self.size_preset_menu.grid(row=4, column=1, columnspan=2, sticky='ew')
        self.size_preset_menu.bind('<<ComboboxSelected>>', self._on_preset_change)

        tk.Label(left_frame, text="Orientation:").grid(row=5, column=0, sticky='w')
        self.orientation_var = tk.StringVar(value='Landscape')
        self.orientation_menu = ttk.Combobox(left_frame, textvariable=self.orientation_var, values=['Landscape', 'Portrait'], state='readonly')
        self.orientation_menu.grid(row=5, column=1, columnspan=2, sticky='ew')
        self.orientation_menu.bind('<<ComboboxSelected>>', self._on_orientation_change)

        tk.Label(left_frame, text="DPI:").grid(row=6, column=0, sticky='w')
        self.dpi_var = tk.IntVar(value=300)
        tk.Entry(left_frame, textvariable=self.dpi_var).grid(row=6, column=1, columnspan=2, sticky='ew')

        tk.Label(left_frame, text="Width (px):").grid(row=7, column=0, sticky='w')
        self.width_var = tk.IntVar(value=3000)
        self.width_entry = tk.Entry(left_frame, textvariable=self.width_var)
        self.width_entry.grid(row=7, column=1, columnspan=2, sticky='ew')

        tk.Label(left_frame, text="Height (px):").grid(row=8, column=0, sticky='w')
        self.height_var = tk.IntVar(value=3000)
        self.height_entry = tk.Entry(left_frame, textvariable=self.height_var)
        self.height_entry.grid(row=8, column=1, columnspan=2, sticky='ew')

        tk.Label(left_frame, text="Output Directory:").grid(row=9, column=0, sticky='w')
        self.output_dir_var = tk.StringVar(value=self.output_dir)
        tk.Entry(left_frame, textvariable=self.output_dir_var).grid(row=9, column=1, sticky='ew')
        tk.Button(left_frame, text="Browse", command=self.select_output_dir).grid(row=9, column=2, padx=(8, 0))

        self.batch_var = tk.BooleanVar(value=False)
        self.batch_check = tk.Checkbutton(left_frame, text="Batch mode (all blend modes)", variable=self.batch_var)
        self.batch_check.grid(row=10, column=0, columnspan=3, pady=(10, 0), sticky='w')

        self.blend_button = tk.Button(left_frame, text="Blend Images", command=self.blend)
        self.blend_button.grid(row=11, column=0, columnspan=3, pady=(10, 5), sticky='ew')

        self.close_button = tk.Button(left_frame, text="Close", command=self.on_close)
        self.close_button.grid(row=12, column=0, columnspan=3, pady=(0, 10), sticky='ew')

        # Add status bar
        self.status_label = tk.Label(left_frame, text="Ready", anchor='w')
        self.status_label.grid(row=13, column=0, columnspan=2, sticky='ew', pady=(8, 0))
        self.progress = ttk.Progressbar(left_frame, mode='indeterminate')
        self.progress.grid(row=13, column=2, sticky='ew', pady=(8, 0))

        # Previews in middle
        tk.Label(middle_frame, text="Background Preview:").pack(anchor='w')
        # width=250 setzt die angeforderte Mindestbreite für dieses Panel
        self.bg_preview = tk.Canvas(middle_frame, bg='gray', height=200, width=250)
        self.bg_preview.pack(fill=tk.BOTH, expand=True, pady=5)
        self.bg_preview.bind('<Configure>', lambda e: self.update_canvas('bg'))

        tk.Label(middle_frame, text="Foreground Preview:").pack(anchor='w')
        self.fg_preview = tk.Canvas(middle_frame, bg='gray', height=200, width=250)
        self.fg_preview.pack(fill=tk.BOTH, expand=True, pady=5)
        self.fg_preview.bind('<Configure>', lambda e: self.update_canvas('fg'))

        # Blended preview in right
        tk.Label(right_frame, text="Blended Preview:").pack(anchor='w')
        # width=350 setzt die angeforderte Mindestbreite für das rechte Panel
        self.blended_preview = tk.Canvas(right_frame, bg='gray', width=350)
        self.blended_preview.pack(fill=tk.BOTH, expand=True, pady=5)
        self.blended_preview.bind('<Configure>', lambda e: self.update_blended_canvas())

        # Load configuration and bind close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.load_config()

    def select_bg(self):
        path = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.gif")])
        if path:
            self.bg_path = path
            self.bg_label.config(text=os.path.basename(path))
            self.update_preview(path, 'bg')
            self.update_blended_canvas()

    def select_fg(self):
        path = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.gif")])
        if path:
            self.fg_path = path
            self.fg_label.config(text=os.path.basename(path))
            self.update_preview(path, 'fg')
            self.update_blended_canvas()

    def select_output_dir(self):
        dir_path = filedialog.askdirectory()
        if dir_path:
            self.output_dir_var.set(dir_path)

    def _apply_orientation(self):
        orient = self.orientation_var.get()
        w = self.width_var.get()
        h = self.height_var.get()

        if orient == 'Landscape' and h > w:
            self.width_var.set(h)
            self.height_var.set(w)
        elif orient == 'Portrait' and w > h:
            self.width_var.set(h)
            self.height_var.set(w)

    def _on_preset_change(self, *_):
        preset = self.size_preset_var.get()
        dpi = self.dpi_var.get()

        def mm_to_px(mm):
            return int(mm / 25.4 * dpi)

        if preset == 'A4 (210×297 mm)':
            self.width_var.set(mm_to_px(210))
            self.height_var.set(mm_to_px(297))
        elif preset == 'A3 (297×420 mm)':
            self.width_var.set(mm_to_px(297))
            self.height_var.set(mm_to_px(420))
        elif preset == '4:3':
            self.width_var.set(3000)
            self.height_var.set(int(3000 * 3 / 4))
        elif preset == '3:2':
            self.width_var.set(3000)
            self.height_var.set(int(3000 * 2 / 3))
        elif preset == '1:1':
            self.width_var.set(3000)
            self.height_var.set(3000)

        self._apply_orientation()
        self.update_blended_canvas()

    def _on_orientation_change(self, *_):
        self._apply_orientation()
        self.update_blended_canvas()

    def update_preview(self, path, which):
        img = Image.open(path)
        if which == 'bg':
            self.bg_img_orig = img
            self.update_canvas('bg')
        else:
            self.fg_img_orig = img
            self.update_canvas('fg')

    def update_canvas(self, which):
        if which == 'bg' and self.bg_img_orig:
            canvas = self.bg_preview
            w = canvas.winfo_width()
            h = canvas.winfo_height()
            if w > 1 and h > 1:
                img = self.bg_img_orig.copy()
                img.thumbnail((w, h))
                self.bg_photo = ImageTk.PhotoImage(img)
                canvas.delete("all")
                canvas.create_image(w//2, h//2, image=self.bg_photo)
        elif which == 'fg' and self.fg_img_orig:
            canvas = self.fg_preview
            w = canvas.winfo_width()
            h = canvas.winfo_height()
            if w > 1 and h > 1:
                img = self.fg_img_orig.copy()
                img.thumbnail((w, h))
                self.fg_photo = ImageTk.PhotoImage(img)
                canvas.delete("all")
                canvas.create_image(w//2, h//2, image=self.fg_photo)

    def update_blended_canvas(self):
        if self.bg_img_orig and self.fg_img_orig:
            canvas = self.blended_preview
            w = canvas.winfo_width()
            h = canvas.winfo_height()
            if w > 1 and h > 1:
                # Determine target size for preview based on user settings
                try:
                    target_w = self.width_var.get()
                    target_h = self.height_var.get()
                except tk.TclError:
                    target_w = 0
                    target_h = 0

                if target_w <= 0 or target_h <= 0:
                    target_w, target_h = self.bg_img_orig.size

                # Calculate preview dimensions fitting in 400x400
                preview_max = 400
                scale = min(preview_max / target_w, preview_max / target_h)
                preview_w = max(1, int(target_w * scale))
                preview_h = max(1, int(target_h * scale))

                # Resize originals to preview size (simulating the final stretch)
                bg_small = self.bg_img_orig.resize((preview_w, preview_h), Image.LANCZOS)
                fg_small = self.fg_img_orig.resize((preview_w, preview_h), Image.LANCZOS)

                # Blend them
                mode_func = self.modes[self.mode_var.get()]
                opacity = self.opacity_var.get()
                try:
                    blended_small = blend_images_preview(bg_small, fg_small, mode_func, opacity)
                    # Scale blended image to fit canvas while maintaining aspect ratio
                    blended_small.thumbnail((w, h), Image.LANCZOS)
                    self.blended_photo = ImageTk.PhotoImage(blended_small)
                    canvas.delete("all")
                    # Center the image
                    img_w, img_h = blended_small.size
                    x = (w - img_w) // 2
                    y = (h - img_h) // 2
                    canvas.create_image(x + img_w//2, y + img_h//2, image=self.blended_photo)
                except Exception as e:
                    canvas.delete("all")
                    canvas.create_text(w//2, h//2, text=f"Preview Error: {str(e)[:50]}", fill="red")

    def _on_param_change(self, event=None):
        current_mode = self.mode_var.get()
        if current_mode in self.mode_descriptions:
            self.mode_tooltip.update_text(self.mode_descriptions[current_mode])
        self.update_blended_canvas()

    def _set_busy(self, busy: bool):
        if busy:
            self.blend_button.config(state=tk.DISABLED)
            self.progress.start(10)
            self.status_label.config(text="Working…")
        else:
            self.blend_button.config(state=tk.NORMAL)
            self.progress.stop()
            self.status_label.config(text="Ready")

    def blend(self):
        if not self.bg_path or not self.fg_path:
            messagebox.showerror("Error", "Please select both background and foreground images.")
            return

        self._set_busy(True)

        # Run blending in a thread so the UI stays responsive
        import threading
        threading.Thread(target=self._blend_worker, daemon=True).start()

    def _blend_worker(self):
        opacity = self.opacity_var.get()
        width = self.width_var.get()
        height = self.height_var.get()
        out_dir = self.output_dir_var.get()

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if self.batch_var.get():
            # Save all modes
            saved_paths = []
            for name, mode_func in self.modes.items():
                try:
                    blended = blend_images(self.bg_path, self.fg_path, mode_func, opacity, width, height)
                    safe_name = name.replace(' ', '_').lower()
                    batch_dir = os.path.join(out_dir, f"batch_{timestamp}")
                    if not os.path.exists(batch_dir):
                        os.makedirs(batch_dir)
                    outfile = os.path.join(batch_dir, f"blended_{safe_name}_{timestamp}.png")
                    blended.save(outfile, "PNG")
                    saved_paths.append(outfile)
                except Exception as e:
                    # Continue with other modes but note the error
                    print(f"Blend mode {name} failed: {e}")

            # Show result for last blend
            if saved_paths:
                last_img = Image.open(saved_paths[-1])
                self.root.after(0, lambda: self._on_blend_done(last_img))
            else:
                self.root.after(0, lambda: messagebox.showerror("Error", "No blend output could be generated."))
                self.root.after(0, lambda: self._set_busy(False))
        else:
            try:
                mode_func = self.modes[self.mode_var.get()]
                blended = blend_images(self.bg_path, self.fg_path, mode_func, opacity, width, height)

                # Generate unique filename
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                if not os.path.exists(out_dir):
                    os.makedirs(out_dir)
                outfile = os.path.join(out_dir, f"blended_{timestamp}.png")
                blended.save(outfile, "PNG")

                self.root.after(0, lambda: self._on_blend_done(blended))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Blending failed: {str(e)}"))
                self.root.after(0, lambda: self._set_busy(False))

    def _on_blend_done(self, blended):
        self._set_busy(False)
        self.show_result(blended)

    def show_result(self, img):
        result_window = tk.Toplevel(self.root)
        result_window.title("Blended Image")

        # Resize for display if too large
        max_size = (800, 600)
        img.thumbnail(max_size, Image.LANCZOS)
        photo = ImageTk.PhotoImage(img)

        label = tk.Label(result_window, image=photo)
        label.image = photo  # Keep reference
        label.pack()

    def show_about(self):
        about_text = "Image Blender v1.0\n\nEin einfaches Tool zum Blenden von Bildern mit verschiedenen Modi.\n\nEntwickelt mit Python, Tkinter, PIL und blend-modes."
        messagebox.showinfo("About", about_text)

    def load_config(self):
        config_file = "config.json"
        if not os.path.exists(config_file):
            return

        try:
            with open(config_file, "r") as f:
                data = json.load(f)

            if "mode" in data: self.mode_var.set(data["mode"])
            if "opacity" in data: self.opacity_var.set(data["opacity"])
            if "size_preset" in data: self.size_preset_var.set(data["size_preset"])
            if "orientation" in data: self.orientation_var.set(data["orientation"])
            if "dpi" in data: self.dpi_var.set(data["dpi"])
            if "width" in data: self.width_var.set(data["width"])
            if "height" in data: self.height_var.set(data["height"])
            if "output_dir" in data: self.output_dir_var.set(data["output_dir"])
            if "batch" in data: self.batch_var.set(data["batch"])

            if "bg_path" in data and os.path.exists(data["bg_path"]):
                self.bg_path = data["bg_path"]
                self.bg_label.config(text=os.path.basename(self.bg_path))
                self.update_preview(self.bg_path, 'bg')

            if "fg_path" in data and os.path.exists(data["fg_path"]):
                self.fg_path = data["fg_path"]
                self.fg_label.config(text=os.path.basename(self.fg_path))
                self.update_preview(self.fg_path, 'fg')

            if self.bg_path and self.fg_path:
                self.update_blended_canvas()

        except Exception as e:
            print(f"Error loading config: {e}")

    def save_config(self):
        data = {
            "mode": self.mode_var.get(),
            "opacity": self.opacity_var.get(),
            "size_preset": self.size_preset_var.get(),
            "orientation": self.orientation_var.get(),
            "dpi": self.dpi_var.get(),
            "width": self.width_var.get(),
            "height": self.height_var.get(),
            "output_dir": self.output_dir_var.get(),
            "batch": self.batch_var.get(),
            "bg_path": self.bg_path,
            "fg_path": self.fg_path
        }
        try:
            with open("config.json", "w") as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f"Error saving config: {e}")

    def on_close(self):
        self.save_config()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = BlendGUI(root)
    root.mainloop()