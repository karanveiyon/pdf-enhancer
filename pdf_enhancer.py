import tkinter as tk
from tkinter import filedialog, messagebox
from pdf2image import convert_from_path
from PIL import ImageEnhance, Image
import numpy as np
import os

# Paper sizes (300 DPI)
PAPER_SIZES = {
    "A4": (2480, 3508),
    "Letter": (2550, 3300),
    "Original": None
}

def process_pdf():
    input_pdf = file_path.get()

    if not input_pdf:
        messagebox.showerror("Error", "Please select a PDF file")
        return

    try:
        brightness = float(brightness_val.get())
        contrast = float(contrast_val.get())
    except:
        messagebox.showerror("Error", "Brightness/Contrast must be numbers")
        return

    paper_type = paper_size.get()
    size = PAPER_SIZES[paper_type]
    output = output_name.get().strip()

    if not output:
        base = os.path.splitext(input_pdf)[0]
        output = base + "_tclean.pdf"
    else:
        if not output.lower().endswith(".pdf"):
            output += ".pdf"

    try:
        pages = convert_from_path(input_pdf, dpi=300)
        processed_images = []

        for page in pages:
            img = ImageEnhance.Brightness(page).enhance(brightness)
            img = ImageEnhance.Contrast(img).enhance(contrast)

            # Crop white borders
            gray = img.convert("L")
            img_np = np.array(gray)
            coords = np.column_stack(np.where(img_np < 240))

            if coords.size > 0:
                y_min, x_min = coords.min(axis=0)
                y_max, x_max = coords.max(axis=0)
                img = img.crop((x_min, y_min, x_max, y_max))

            # Resize if paper size selected
            if size:
                ratio = min(size[0] / img.width, size[1] / img.height)
                new_size = (int(img.width * ratio), int(img.height * ratio))
                img = img.resize(new_size, Image.LANCZOS)

                canvas = Image.new("RGB", size, "white")
                x = (size[0] - img.width) // 2
                y = (size[1] - img.height) // 2
                canvas.paste(img, (x, y))
                img = canvas

            processed_images.append(img)

        processed_images[0].save(
            output,
            save_all=True,
            append_images=processed_images[1:]
        )

        messagebox.showinfo("Success", f"Saved as:\n{output}")

    except Exception as e:
        messagebox.showerror("Error", str(e))


def browse_file():
    filename = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
    file_path.set(filename)


# GUI
root = tk.Tk()
root.title("Techscription's PDF Brightener")
root.geometry("400x350")
tk.Label(
    root,
    text="📄 Techscription's PDF Tool",
    font=("Arial", 18, "bold"),
    fg="darkblue"
).pack(pady=10)
file_path = tk.StringVar()
brightness_val = tk.StringVar(value="2.0")
contrast_val = tk.StringVar(value="2.0")
output_name = tk.StringVar()
paper_size = tk.StringVar(value="A4")

tk.Label(root, text="Select PDF").pack()
tk.Entry(root, textvariable=file_path, width=40).pack()
tk.Button(root, text="Browse", command=browse_file).pack(pady=5)

tk.Label(root, text="Brightness (1.0 - 3.0)").pack()
tk.Entry(root, textvariable=brightness_val).pack()

tk.Label(root, text="Contrast (1.0 - 3.0)").pack()
tk.Entry(root, textvariable=contrast_val).pack()

tk.Label(root, text="Paper Size").pack()
tk.OptionMenu(root, paper_size, *PAPER_SIZES.keys()).pack()

tk.Label(root, text="Output File Name (optional)").pack()
tk.Entry(root, textvariable=output_name).pack()

tk.Button(root, text="Process PDF", command=process_pdf, bg="green", fg="white").pack(pady=15)

root.mainloop()
