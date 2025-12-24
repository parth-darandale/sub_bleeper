import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import json
import os
from censor_backend import SubtitleCensor, GrammarChecker


class SubtitleCensorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🎬 Subtitle Censor Tool")
        self.root.geometry("1200x850")
        self.root.resizable(True, True)
        
        # Initialize both components
        self.censor = SubtitleCensor('profanity_dict.json')
        self.grammar_checker = GrammarChecker()
        built_in, custom = self.censor.get_stats()
        self.profanity_file = 'profanity_dict.json'

        # Title
        title_frame = tk.Frame(root, bg="#2c3e50", pady=15)
        title_frame.pack(fill=tk.X)

        title_label = tk.Label(
            title_frame,
            text="🎬 Subtitle Censor Tool",
            font=("Arial", 18, "bold"),
            bg="#2c3e50",
            fg="white",
        )
        title_label.pack()

        stats_label = tk.Label(
            title_frame,
            text=(
                f"📖 Dictionary: {built_in} built-in + {custom} custom | "
                f"⚡ FAST & STABLE"
            ),
            font=("Arial", 10),
            bg="#2c3e50",
            fg="#ecf0f1",
        )
        stats_label.pack()

        # Grammar toggle
        status_frame = tk.Frame(root, padx=10, pady=5, bg="#ecf0f1")
        status_frame.pack(fill=tk.X)

        self.use_grammar = tk.BooleanVar(value=True)
        
        grammar_check = tk.Checkbutton(
            status_frame,
            text="✅ Enable Grammar Fixing",
            variable=self.use_grammar,
            font=("Arial", 10, "bold"),
            bg="#ecf0f1",
            fg="#27ae60",
        )
        grammar_check.pack(anchor=tk.W, padx=10)

        # Main content area with two columns
        main_frame = tk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # LEFT COLUMN: Processing controls
        left_frame = tk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        # Buttons
        button_frame = tk.Frame(left_frame)
        button_frame.pack(fill=tk.X, pady=5)

        tk.Button(
            button_frame,
            text="📁 Process Single File",
            command=self.censor_single_file,
            width=18,
            height=2,
            bg="#3498db",
            fg="white",
            font=("Arial", 10, "bold"),
        ).pack(side=tk.LEFT, padx=2)

        tk.Button(
            button_frame,
            text="📂 Process All Files",
            command=self.censor_all_files,
            width=18,
            height=2,
            bg="#27ae60",
            fg="white",
            font=("Arial", 10, "bold"),
        ).pack(side=tk.LEFT, padx=2)

        tk.Button(
            button_frame,
            text="🧪 Test Processing",
            command=self.test_both,
            width=18,
            height=2,
            bg="#f39c12",
            fg="white",
            font=("Arial", 10, "bold"),
        ).pack(side=tk.LEFT, padx=2)

        # Output
        output_frame = tk.LabelFrame(
            left_frame,
            text="📝 Output Log",
            font=("Arial", 11, "bold"),
            padx=10,
            pady=10,
        )
        output_frame.pack(fill=tk.BOTH, expand=True)

        self.output_text = scrolledtext.ScrolledText(
            output_frame, height=20, width=60, font=("Courier", 9)
        )
        self.output_text.pack(fill=tk.BOTH, expand=True)

        # RIGHT COLUMN: Profanity dictionary editor
        right_frame = tk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))

        # Profanity dictionary frame
        dict_frame = tk.LabelFrame(
            right_frame,
            text="📖 Profanity Dictionary",
            font=("Arial", 11, "bold"),
            padx=10,
            pady=10,
        )
        dict_frame.pack(fill=tk.BOTH, expand=True)

        # Dictionary display
        dict_display_frame = tk.Frame(dict_frame)
        dict_display_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 5))

        scrollbar = tk.Scrollbar(dict_display_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.dict_text = tk.Text(
            dict_display_frame,
            height=20,
            width=35,
            font=("Courier", 9),
            yscrollcommand=scrollbar.set
        )
        self.dict_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.dict_text.yview)

        # Add/Remove buttons
        button_frame2 = tk.Frame(dict_frame)
        button_frame2.pack(fill=tk.X, pady=5)

        tk.Label(dict_frame, text="Word to censor:", font=("Arial", 9)).pack(anchor=tk.W)
        self.word_entry = tk.Entry(dict_frame, width=35)
        self.word_entry.pack(anchor=tk.W, pady=2)

        tk.Label(dict_frame, text="Replacement:", font=("Arial", 9)).pack(anchor=tk.W)
        self.replacement_entry = tk.Entry(dict_frame, width=35)
        self.replacement_entry.pack(anchor=tk.W, pady=2)

        tk.Button(
            dict_frame,
            text="➕ Add Word",
            command=self.add_to_dict,
            bg="#27ae60",
            fg="white",
            font=("Arial", 9, "bold"),
            width=15,
        ).pack(side=tk.LEFT, padx=2, pady=5)

        tk.Button(
            dict_frame,
            text="❌ Remove Selected",
            command=self.remove_from_dict,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 9, "bold"),
            width=15,
        ).pack(side=tk.LEFT, padx=2, pady=5)

        tk.Button(
            dict_frame,
            text="💾 Save",
            command=self.save_dict,
            bg="#9b59b6",
            fg="white",
            font=("Arial", 9, "bold"),
            width=15,
        ).pack(side=tk.LEFT, padx=2, pady=5)

        tk.Button(
            dict_frame,
            text="🔄 Reload",
            command=self.reload_dict,
            bg="#3498db",
            fg="white",
            font=("Arial", 9, "bold"),
            width=15,
        ).pack(side=tk.LEFT, padx=2, pady=5)

        # Initial setup
        self.profanity_dict = {}
        self.reload_dict()
        
        self.log("✅ Subtitle Censor Tool Ready!")
        self.log(f"📖 Loaded {built_in} built-in profanities + {custom} custom")
        self.log("🤖 Grammar fixing: ON (click checkbox to toggle)")

    def log(self, message):
        """Add message to output text."""
        self.output_text.insert(tk.END, message + "\n")
        self.output_text.see(tk.END)
        self.root.update()

    def reload_dict(self):
        """Reload profanity dictionary from file."""
        try:
            if os.path.exists(self.profanity_file):
                with open(self.profanity_file, 'r', encoding='utf-8') as f:
                    self.profanity_dict = json.load(f)
            else:
                self.profanity_dict = {}
            self.update_dict_display()
            self.log("🔄 Dictionary reloaded")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load dictionary: {e}")

    def update_dict_display(self):
        """Update the dictionary display box."""
        self.dict_text.delete("1.0", tk.END)
        for word, replacement in sorted(self.profanity_dict.items()):
            self.dict_text.insert(tk.END, f"{word} → {replacement}\n")

    def add_to_dict(self):
        """Add a word to the dictionary."""
        word = self.word_entry.get().strip()
        replacement = self.replacement_entry.get().strip()

        if not word or not replacement:
            messagebox.showerror("Error", "Enter both word and replacement!")
            return

        self.profanity_dict[word.lower()] = replacement
        self.update_dict_display()
        self.word_entry.delete(0, tk.END)
        self.replacement_entry.delete(0, tk.END)
        self.log(f"✅ Added: {word} → {replacement}")

    def remove_from_dict(self):
        """Remove selected word from dictionary."""
        try:
            # Get cursor position
            cursor_line = self.dict_text.index(tk.INSERT).split('.')[0]
            line_text = self.dict_text.get(f"{cursor_line}.0", f"{cursor_line}.end")
            
            if line_text and " → " in line_text:
                word = line_text.split(" → ")[0].strip()
                if word in self.profanity_dict:
                    del self.profanity_dict[word]
                    self.update_dict_display()
                    self.log(f"❌ Removed: {word}")
                else:
                    messagebox.showwarning("Warning", "Word not found!")
            else:
                messagebox.showwarning("Warning", "Click on a word to remove it!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to remove: {e}")

    def save_dict(self):
        """Save dictionary to file."""
        try:
            with open(self.profanity_file, 'w', encoding='utf-8') as f:
                json.dump(self.profanity_dict, f, indent=2, ensure_ascii=False)
            messagebox.showinfo("Success", "Dictionary saved!")
            self.log("💾 Dictionary saved to file")
            # Reload censor to use new dictionary
            self.censor = SubtitleCensor(self.profanity_file)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {e}")

    def censor_single_file(self):
        """Process single file with optional grammar fixing."""
        file_path = filedialog.askopenfilename(
            title="Select .srt file",
            filetypes=[("SRT files", "*.srt"), ("All files", "*.*")],
        )

        if file_path:
            self.log(f"\n📂 Processing: {file_path}")
            
            grammar = self.grammar_checker if self.use_grammar.get() else None
            
            if grammar:
                self.log("⚙️ Applying: Profanity censoring + Grammar fixing")
            else:
                self.log("⚙️ Applying: Profanity censoring only")
            
            self.root.update()

            success, message = self.censor.censor_subtitle_file(
                file_path,
                grammar_checker=grammar
            )
            
            self.log(message)
            
            if success:
                self.log("✅ Processing complete!")
                messagebox.showinfo("Success", f"✅ File processed!\n\n{message}")
            else:
                messagebox.showerror("Error", message)

    def censor_all_files(self):
        """Process all files in folder with optional grammar fixing."""
        folder = filedialog.askdirectory(title="Select folder with .srt files")

        if folder:
            self.log(f"\n📂 Processing folder: {folder}")
            
            grammar = self.grammar_checker if self.use_grammar.get() else None
            
            if grammar:
                self.log("⚙️ Applying: Profanity censoring + Grammar fixing")
            else:
                self.log("⚙️ Applying: Profanity censoring only")
            
            self.root.update()

            success, message = self.censor.censor_all_srt_files(
                folder,
                grammar_checker=grammar
            )
            
            self.log(message)
            
            if success:
                self.log("\n✅ Batch processing complete!")
                messagebox.showinfo("Success", "✅ All files processed!")
            else:
                messagebox.showerror("Error", message)

    def test_both(self):
        """Test dialog showing processing with optional grammar."""
        test_window = tk.Toplevel(self.root)
        test_window.title("Test Processing")
        test_window.geometry("800x500")

        tk.Label(
            test_window,
            text="Enter subtitle text to test:",
            font=("Arial", 10, "bold"),
        ).pack(pady=5)

        input_text = scrolledtext.ScrolledText(test_window, height=5, width=90)
        input_text.pack(pady=5, padx=10)

        tk.Label(
            test_window,
            text="📝 Result:",
            font=("Arial", 10, "bold"),
        ).pack(pady=5)

        output = scrolledtext.ScrolledText(test_window, height=4, width=90)
        output.pack(pady=5, padx=10)

        def do_test():
            """Test processing."""
            text = input_text.get("1.0", tk.END).strip()
            
            if not text:
                messagebox.showerror("Error", "Please enter some text!")
                return

            result = self.censor.censor_text(text)
            
            if self.use_grammar.get():
                corrected, _ = self.grammar_checker.improve_subtitle(result)
                result = corrected if corrected else result

            output.delete("1.0", tk.END)
            output.insert(tk.END, result)

        tk.Button(
            test_window,
            text="🚀 Test",
            command=do_test,
            bg="#27ae60",
            fg="white",
            font=("Arial", 11, "bold"),
            width=30,
        ).pack(pady=10)


if __name__ == "__main__":
    root = tk.Tk()
    gui = SubtitleCensorGUI(root)
    root.mainloop()
