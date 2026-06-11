import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import sys

from main import save_to_excel

# Project root path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from parser.file_reader import extract_text
from parser.extractor import extract_data
from summary import generate_summary


selected_folder = ""
master_file = ""


# =========================
# SELECT RESUME FOLDER
# =========================
def select_resume_folder():

    global selected_folder

    folder = filedialog.askdirectory(
        title="Select Resume Folder"
    )

    if folder:

        selected_folder = folder

        resume_label.config(text=folder)


# =========================
# GENERATE MASTER DATA
# =========================
def generate_master():

    global selected_folder
    global status
    global root

    # =========================
    # VALIDATE FOLDER
    # =========================

    if not selected_folder:

        messagebox.showerror(
            "Error",
            "Please select resume folder first"
        )

        return

    resume_files = []

    # =========================
    # GET ALL RESUMES
    # =========================

    for file in os.listdir(selected_folder):

        if file.lower().endswith((".pdf", ".docx")):

            full_path = os.path.join(
                selected_folder,
                file
            )

            resume_files.append(full_path)

    if not resume_files:

        messagebox.showerror(
            "Error",
            "No PDF/DOCX files found"
        )

        return

    all_data = []

    # =========================
    # START LOADING
    # =========================

    status.set("Processing resumes...")

    generate_btn.config(
        text="Processing...",
        state="disabled"
    )

    progress.start(10)

    root.update()

    # =========================
    # PROCESS RESUMES
    # =========================

    for file in resume_files:

        try:

            text = extract_text(file)

            if not text:
                continue

            data = extract_data(
                text,
                file
            )

            all_data.append(data)

            # Update UI continuously
            root.update()

        except Exception as e:

            print(f"Error processing {file}")
            print(e)

    # =========================
    # NO DATA CHECK
    # =========================

    if not all_data:

        progress.stop()

        generate_btn.config(
            text="Generate Master Data",
            state="normal"
        )

        status.set("Ready")

        messagebox.showerror(
            "Error",
            "No data extracted from resumes"
        )

        return

    # =========================
    # SAVE FILE DIALOG
    # =========================

    output_path = filedialog.asksaveasfilename(

        title="Save Master Data",

        defaultextension=".xlsx",

        filetypes=[("Excel Files", "*.xlsx")],

        initialfile="resumes_master_data.xlsx"
    )

    # User cancelled save
    if not output_path:

        progress.stop()

        generate_btn.config(
            text="Generate Master Data",
            state="normal"
        )

        status.set("Ready")

        return

    # =========================
    # SAVE EXCEL
    # =========================

    try:

        save_to_excel(
            all_data,
            output_path
        )

        # =========================
        # STOP LOADING
        # =========================

        progress.stop()

        generate_btn.config(
            text="Generate Master Data",
            state="normal"
        )

        status.set(
            "Master Data Generated Successfully"
        )

        messagebox.showinfo(

            "Success",

            f"Master data saved successfully\n\n{output_path}"
        )

    except Exception as e:

        progress.stop()

        generate_btn.config(
            text="Generate Master Data",
            state="normal"
        )

        status.set("Error occurred")

        import traceback

        error_message = traceback.format_exc()

        print(error_message)

        messagebox.showerror(
            "Error",
            error_message
        )


# =========================
# SELECT MASTER FILE
# =========================
def select_master_file():

    global master_file

    file = filedialog.askopenfilename(
        title="Select Master Data File",
        filetypes=[("Excel Files", "*.xlsx")]
    )

    if file:

        master_file = file

        master_label.config(text=file)


# =========================
# GENERATE SUMMARY
# =========================
def generate_summary_sheet():

    global master_file

    if not master_file:

        messagebox.showerror(
            "Error",
            "Please select master data file"
        )

        return

    try:

        status.set("Generating summary...")

        root.update()

        generate_summary(master_file)

        status.set("Summary Generated Successfully")

        messagebox.showinfo(
            "Success",
            "Summary sheet generated successfully"
        )

    except Exception as e:

        import traceback

        error_message = traceback.format_exc()

        print(error_message)

        messagebox.showerror(
            "Error",
            error_message
        )


# =========================
# MAIN UI
# =========================

root = tk.Tk()

root.title("Resume Parser Tool")

root.geometry("700x550")

root.configure(bg="#f5f7fa")


# =========================
# STYLE
# =========================

style = ttk.Style()

style.theme_use("clam")


# =========================
# TITLE
# =========================

title = tk.Label(
    root,
    text="Resume Parser Tool",
    font=("Arial", 18, "bold"),
    bg="#f5f7fa"
)

title.pack(pady=15)


# =========================
# MAIN FRAME
# =========================

frame = tk.Frame(
    root,
    bg="white",
    bd=2,
    relief="groove"
)

frame.pack(
    padx=20,
    pady=10,
    fill="both",
    expand=True
)


# =========================
# STEP 1
# =========================

step1 = tk.Label(
    frame,
    text="Step 1 : Generate Master Data",
    font=("Arial", 12, "bold"),
    bg="white"
)

step1.pack(pady=10)


# =========================
# SELECT FOLDER BUTTON
# =========================

select_btn = tk.Button(
    frame,
    text="Select Resume Folder",
    command=select_resume_folder,
    bg="#4CAF50",
    fg="white",
    width=25,
    height=2
)

select_btn.pack(pady=5)


# =========================
# FOLDER LABEL
# =========================

resume_label = tk.Label(
    frame,
    text="No folder selected",
    bg="white",
    wraplength=600
)

resume_label.pack()


# =========================
# GENERATE BUTTON
# =========================

generate_btn = tk.Button(
    frame,
    text="Generate Master Data",
    command=generate_master,
    bg="#2196F3",
    fg="white",
    width=25,
    height=2
)

generate_btn.pack(pady=15)


# =========================
# PROGRESS BAR
# =========================

progress = ttk.Progressbar(
    frame,
    mode="indeterminate",
    length=300
)

progress.pack(pady=5)


# =========================
# SEPARATOR
# =========================

separator = ttk.Separator(frame)

separator.pack(fill="x", pady=20)


# =========================
# STEP 2
# =========================

step2 = tk.Label(
    frame,
    text="Step 2 : Generate Summary Sheet",
    font=("Arial", 12, "bold"),
    bg="white"
)

step2.pack(pady=10)


# =========================
# SELECT MASTER FILE
# =========================

master_btn = tk.Button(
    frame,
    text="Select Master Data File",
    command=select_master_file,
    bg="#4CAF50",
    fg="white",
    width=25,
    height=2
)

master_btn.pack(pady=5)


# =========================
# MASTER LABEL
# =========================

master_label = tk.Label(
    frame,
    text="No master file selected",
    bg="white",
    wraplength=600
)

master_label.pack()


# =========================
# SUMMARY BUTTON
# =========================

summary_btn = tk.Button(
    frame,
    text="Generate Summary Sheet",
    command=generate_summary_sheet,
    bg="#FF9800",
    fg="white",
    width=25,
    height=2
)

summary_btn.pack(pady=15)


# =========================
# STATUS BAR
# =========================

status = tk.StringVar()

status.set("Ready")

status_bar = tk.Label(
    root,
    textvariable=status,
    bd=1,
    relief="sunken",
    anchor="w"
)

status_bar.pack(
    side="bottom",
    fill="x"
)


# =========================
# RUN APP
# =========================

root.mainloop()