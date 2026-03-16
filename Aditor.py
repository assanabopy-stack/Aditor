from tkinter import *
from tkinter import filedialog, messagebox
import keyword
import re
from tkinter import ttk
import subprocess

class Editior():
    def __init__(self, root):
        self.root = root
        self.root.title("Aditor")
        self.root.geometry("900x600")

        # Frame للأزرار بدل الـ Menu
        btn_frame = Frame(root)
        btn_frame.pack(side="bottom", fill="x")
        Button(btn_frame, text="Open", command=self.open_file).pack(side="left")
        Button(btn_frame, text="Save", command=self.save_file).pack(side="left")
        Button(btn_frame, text="Run", command=self.run_python_file).pack(side="left")
        Button(btn_frame, text="Exit", command=self.on_close).pack(side="left")
        
        # Notebook للتبويبات
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        # افتح تبويب أول
        self.new_tab()
    def on_close(self):
        if messagebox.askokcancel("Quit", "Do you really want to quit?"):
            self.root.destroy()
    def new_tab(self, content="", title="Untitled"):
        tab = Frame(self.notebook)
        self.notebook.add(tab, text=title)
        self.notebook.select(tab)

        text = Text(tab, wrap="word", undo=True, bg="#121212", fg="#ffffff",
                    insertbackground="white", font=("Consolas", 12))
        text.pack(fill="both", expand=True)

        # Bind events لكل Text
        text.bind("<KeyRelease>", self.on_key_release)
        text.bind("<Return>", self.auto_indent)
        text.bind("<Control-z>", lambda e: text.edit_undo())
        text.bind("<Control-y>", lambda e: text.edit_redo())

        text.insert("1.0", content)
        tab.text_widget = text

    def current_text(self):
        if not self.notebook.tabs():
            return None
        tab = self.notebook.nametowidget(self.notebook.select())
        return getattr(tab, 'text_widget', None)

    def on_key_release(self, event):
        text = self.current_text()
        if text is None:
            return
        if hasattr(self, 'highlight_after_id'):
            self.root.after_cancel(self.highlight_after_id)
        self.highlight_after_id = self.root.after(20, self.highlight)

    def open_file(self):
        path = filedialog.askopenfilename(filetypes=[("Python Files", "*.py")])
        if path:
            with open(path, "r") as f:
                content = f.read()
            name = path.split("/")[-1]
            self.new_tab(content, name)

    def save_file(self):
        text = self.current_text()
        if text is None:
            return
        path = filedialog.asksaveasfilename(defaultextension=".py", filetypes=[("Python Files", "*.py")])
        if path:
            with open(path, "w") as f:
                f.write(text.get("1.0", "end"))
            messagebox.showinfo("saved", "saved correctly")

    def auto_indent(self, event):
        text = self.current_text()
        if text is None:
            return
        line = text.get("insert linestart", "insert")
        spaces = len(line) - len(line.lstrip())
        text.insert("insert", "\n" + " " * spaces)
        return "break"

    def highlight(self, event=None):
        text = self.current_text()
        if text is None:
            return

        content = text.get("1.0", "end")
        text.tag_remove("keyword", "1.0", "end")
        text.tag_remove("string", "1.0", "end")
        text.tag_remove("comment", "1.0", "end")
        text.tag_remove("number", "1.0", "end")

        # كلمات بايثون
        for kw in keyword.kwlist:
            for match in re.finditer(r'\b' + kw + r'\b', content):
                start = f"1.0+{match.start()}c"
                end = f"1.0+{match.end()}c"
                text.tag_add("keyword", start, end)

        # Strings
        for match in re.finditer(r'(\".*?\"|\'.*?\')', content):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            text.tag_add("string", start, end)

        # Comments
        for match in re.finditer(r'#.*', content):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            text.tag_add("comment", start, end)

        # Numbers
        for match in re.finditer(r'\b\d+\b', content):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            text.tag_add("number", start, end)

        # Configure tags
        text.tag_config("keyword", foreground="blue")
        text.tag_config("string", foreground="green")
        text.tag_config("comment", foreground="gray")
        text.tag_config("number", foreground="orange")

    def run_python_file(self):
        text = self.current_text()
        if text is None:
            return
        file_path = filedialog.asksaveasfilename(defaultextension=".py", filetypes=[("Python Files", "*.py")])
        if file_path:
            with open(file_path, "w") as f:
                f.write(text.get("1.0", "end"))

            try:
                output = subprocess.run(["python3", file_path], capture_output=True, text=True)
                messagebox.showinfo("Output", output.stdout if output.stdout else "No output")
            except Exception as e:
                messagebox.showerror("Error", str(e))


root = Tk()
Editior(root)
root.mainloop()






