# -*- coding: utf-8 -*-

import os
import threading

import customtkinter as ctk  # type: ignore

from tkinter import filedialog

from core.batch_manager import BatchManager
from config import OUTPUT_DIR, VOICE_CONFIG
from ui.theme import COLORS, FONT, CORNER_RADIUS


class BatchPanel(ctk.CTkToplevel):

    def __init__(self, master, voice_panel=None):
        super().__init__(master)

        self.title("批量转换")
        self.geometry("680x520")
        self.minsize(500, 400)
        self.configure(fg_color=COLORS["panel"])
        self.transient(master)
        self.after(200, lambda: self.iconbitmap(default=""))

        self.files = []
        self.voice_panel = voice_panel
        self.manager = BatchManager()
        self.protocol("WM_DELETE_WINDOW", self.withdraw)
        self.create_ui()

    def create_ui(self):
        # 顶栏
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 0))

        ctk.CTkLabel(
            header, text="📂 批量文本转语音",
            font=FONT["header"], text_color=COLORS["text"],
        ).pack(side="left")

        ctk.CTkLabel(
            header, text="每行文本生成一个 MP3",
            font=FONT["small"], text_color=COLORS["secondary"],
        ).pack(side="left", padx=(10, 0))

        # 文件列表
        list_frame = ctk.CTkFrame(
            self, fg_color=COLORS["card"], corner_radius=CORNER_RADIUS,
        )
        list_frame.pack(fill="both", expand=True, padx=24, pady=(12, 16))

        self.file_box = ctk.CTkTextbox(
            list_frame, font=FONT["small"],
            fg_color=COLORS["panel"],
            border_color=COLORS["border"],
            border_width=1,
            corner_radius=8,
            text_color=COLORS["text"],
        )
        self.file_box.pack(fill="both", expand=True, padx=14, pady=14)
        self.file_box.insert("0.0", "尚未添加文件，点击下方「添加文件」选择 txt 文件\n")

        # 底部按钮
        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(fill="x", padx=24, pady=(0, 8))

        btn_group = ctk.CTkFrame(bottom, fg_color="transparent")
        btn_group.pack(side="left")

        self.add_btn = ctk.CTkButton(
            btn_group,
            text="＋  添加文件",
            width=120, height=38,
            font=FONT["normal"],
            fg_color=COLORS["card"],
            hover_color=COLORS["card_hover"],
            border_color=COLORS["border"],
            border_width=1,
            corner_radius=8,
            text_color=COLORS["text"],
            command=self.add_files,
        )
        self.add_btn.pack(side="left", padx=(0, 8))

        self.start_btn = ctk.CTkButton(
            btn_group,
            text="▶  开始转换",
            width=130, height=38,
            font=FONT["normal"],
            fg_color=COLORS["success"],
            hover_color=COLORS["success_hover"],
            corner_radius=8,
            command=self.start_batch,
        )
        self.start_btn.pack(side="left", padx=4)

        self.stop_btn = ctk.CTkButton(
            btn_group,
            text="⏹  停止",
            width=100, height=38,
            font=FONT["normal"],
            fg_color=COLORS["danger"],
            hover_color=COLORS["danger_hover"],
            corner_radius=8,
            command=self.stop_batch,
        )
        self.stop_btn.pack(side="left", padx=4)

        # 右侧进度
        progress_group = ctk.CTkFrame(bottom, fg_color="transparent")
        progress_group.pack(side="right")

        self.status = ctk.CTkLabel(
            progress_group, text="等待任务",
            font=FONT["small"], text_color=COLORS["secondary"],
        )
        self.status.pack(side="right", padx=(10, 0))

        self.progress = ctk.CTkProgressBar(
            progress_group, width=180, height=8,
            progress_color=COLORS["success"],
            fg_color=COLORS["border"],
            corner_radius=4,
        )
        self.progress.pack(side="right")
        self.progress.set(0)

    def add_files(self):
        files = filedialog.askopenfilenames(filetypes=[("文本文件", "*.txt")])
        for file in files:
            if file not in self.files:
                self.files.append(file)
        if self.files:
            self.file_box.delete("0.0", "end")
            for f in self.files:
                self.file_box.insert("end", f + "\n")

    def start_batch(self):
        if not self.files:
            self.update_status("请先添加文件")
            return
        self.start_btn.configure(state="disabled", text="⏳  转换中...")
        self.progress.set(0)
        threading.Thread(target=self.batch_worker, daemon=True).start()

    def batch_worker(self):
        self.update_status("开始批量转换...")

        if self.voice_panel:
            voice_config, speed = self.voice_panel.get_config()
        else:
            voice_config = list(VOICE_CONFIG.values())[0]
            speed = 1.0

        total_files = len(self.files)

        for file_idx, file in enumerate(self.files):
            if self.manager.stop_flag:
                self.update_status("任务已停止")
                self.after(0, lambda: self.start_btn.configure(
                    state="normal", text="▶  开始转换",
                ))
                return

            base_name = os.path.splitext(os.path.basename(file))[0]
            file_output_dir = os.path.join(OUTPUT_DIR, base_name)

            def line_status(idx, total, preview):
                self.update_status(
                    f"文件 {file_idx + 1}/{total_files}: {base_name} — "
                    f"第 {idx + 1}/{total} 行: {preview}..."
                )

            self.update_status(f"正在处理 {file_idx + 1}/{total_files}: {base_name}")
            self.manager.convert_file(
                file, file_output_dir, voice_config, speed,
                line_callback=line_status,
            )
            self.update_progress((file_idx + 1) / total_files)

        self.update_status(f"✅ 全部完成，共 {total_files} 个文件")
        self.after(0, lambda: self.start_btn.configure(
            state="normal", text="▶  开始转换",
        ))

    def stop_batch(self):
        self.manager.stop()

    def update_progress(self, value):
        self.after(0, lambda: self.progress.set(value))

    def update_status(self, text):
        self.after(0, lambda: self.status.configure(text=text))
