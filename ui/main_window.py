# -*- coding: utf-8 -*-

import os
import threading

import customtkinter as ctk  # type: ignore

from tkinter import messagebox

from ui.theme import COLORS, FONT, WINDOW_SIZE, CORNER_RADIUS
from ui.voice_panel import VoicePanel
from ui.batch_panel import BatchPanel
from ui.theme_panel import ThemePanel

from core.tts_engine import TTSEngine
from core.text_splitter import split_text
from core.audio_processor import AudioProcessor

from config import OUTPUT_DIR, TEMP_DIR, generate_filename


class MainWindow(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Voice Studio")
        self.geometry(WINDOW_SIZE)
        self.minsize(900, 600)
        self.configure(fg_color=COLORS["bg"])

        self.tts = TTSEngine()
        self.audio = AudioProcessor()
        self.stop_flag = False
        self.batch_panel = None
        self.theme_panel = None

        self.bind("<FocusIn>", self._on_focus)
        self.create_ui()

    # ================================================================
    # UI 构建（可重复调用）
    # ================================================================
    def create_ui(self):
        """构建 UI —— 如果已有子控件则先清空"""
        for child in self.winfo_children():
            child.destroy()

        # ========== 顶栏 ==========
        self.header = ctk.CTkFrame(
            self, fg_color=COLORS["panel"], height=56, corner_radius=0,
        )
        self.header.pack(fill="x")
        self.header.pack_propagate(False)

        header_inner = ctk.CTkFrame(self.header, fg_color="transparent")
        header_inner.pack(fill="both", padx=24)

        ctk.CTkLabel(
            header_inner, text="Voice Studio",
            font=FONT["title"], text_color=COLORS["text"],
        ).pack(side="left", pady=10)

        ctk.CTkLabel(
            header_inner, text="文本转语音工具",
            font=FONT["small"], text_color=COLORS["secondary"],
        ).pack(side="left", padx=(12, 0), pady=14)

        self.theme_btn = ctk.CTkButton(
            header_inner, text="🎨", width=38, height=38,
            font=("Segoe UI Emoji", 14),
            fg_color="transparent",
            hover_color=COLORS["card_hover"],
            corner_radius=8,
            command=self.show_theme,
        )
        self.theme_btn.pack(side="right", pady=8)

        # ========== 主体 ==========
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=16, pady=(12, 8))
        main.grid_columnconfigure(0, weight=3)
        main.grid_columnconfigure(1, weight=1)
        main.grid_rowconfigure(0, weight=1)

        # ---------- 左侧：文本输入 ----------
        self.left_card = ctk.CTkFrame(
            main, fg_color=COLORS["card"], corner_radius=CORNER_RADIUS,
        )
        self.left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        left_header = ctk.CTkFrame(self.left_card, fg_color="transparent")
        left_header.pack(fill="x", padx=20, pady=(16, 6))

        ctk.CTkLabel(
            left_header, text="📝 文本输入",
            font=FONT["header"], text_color=COLORS["text"],
        ).pack(side="left")

        self.word_count = ctk.CTkLabel(
            left_header, text="0 字",
            font=FONT["small"], text_color=COLORS["secondary"],
        )
        self.word_count.pack(side="right")

        self.text_box = ctk.CTkTextbox(
            self.left_card,
            font=FONT["normal"],
            fg_color=COLORS["panel"],
            border_color=COLORS["border"],
            border_width=1,
            corner_radius=8,
            text_color=COLORS["text"],
            wrap="word",
        )
        self.text_box.pack(fill="both", expand=True, padx=20, pady=(4, 16))
        self.text_box.insert("0.0", "请输入需要转换的文本...")
        self.text_box.bind("<KeyRelease>", self.update_words)

        # ---------- 右侧：音色面板 ----------
        self.right_card = ctk.CTkFrame(
            main, fg_color=COLORS["card"], corner_radius=CORNER_RADIUS,
        )
        self.right_card.grid(row=0, column=1, sticky="nsew")

        self.voice_panel = VoicePanel(self.right_card)
        self.voice_panel.pack(fill="both", expand=True)

        # ========== 底部控制栏 ==========
        self.bottom_bar = ctk.CTkFrame(
            self, fg_color=COLORS["panel"], height=72, corner_radius=0,
        )
        self.bottom_bar.pack(fill="x", side="bottom")
        self.bottom_bar.pack_propagate(False)

        bottom_inner = ctk.CTkFrame(self.bottom_bar, fg_color="transparent")
        bottom_inner.pack(fill="both", padx=20)

        btn_group = ctk.CTkFrame(bottom_inner, fg_color="transparent")
        btn_group.pack(side="left", pady=14)

        self.generate_btn = ctk.CTkButton(
            btn_group,
            text="▶  开始生成",
            width=140, height=38,
            font=FONT["normal"],
            fg_color=COLORS["success"],
            hover_color=COLORS["success_hover"],
            corner_radius=8,
            command=self.start_generate,
        )
        self.generate_btn.pack(side="left", padx=(0, 8))

        self.stop_btn = ctk.CTkButton(
            btn_group,
            text="⏹  停止",
            width=100, height=38,
            font=FONT["normal"],
            fg_color=COLORS["danger"],
            hover_color=COLORS["danger_hover"],
            corner_radius=8,
            command=self.stop_generate,
        )
        self.stop_btn.pack(side="left", padx=4)

        ctk.CTkFrame(
            btn_group, width=1, height=24, fg_color=COLORS["border"],
        ).pack(side="left", padx=12)

        self.batch_btn = ctk.CTkButton(
            btn_group,
            text="📂  批量转换",
            width=130, height=38,
            font=FONT["normal"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            corner_radius=8,
            command=self.show_batch,
        )
        self.batch_btn.pack(side="left", padx=4)

        self.folder_btn = ctk.CTkButton(
            btn_group,
            text="📁  打开目录",
            width=120, height=38,
            font=FONT["normal"],
            fg_color=COLORS["card"],
            hover_color=COLORS["card_hover"],
            border_color=COLORS["border"],
            border_width=1,
            corner_radius=8,
            text_color=COLORS["text"],
            command=self.open_folder,
        )
        self.folder_btn.pack(side="left", padx=4)

        # 右侧：进度条 + 状态
        status_group = ctk.CTkFrame(bottom_inner, fg_color="transparent")
        status_group.pack(side="right", pady=10)

        self.status = ctk.CTkLabel(
            status_group, text="就绪",
            font=FONT["status"], text_color=COLORS["secondary"],
        )
        self.status.pack(side="right", padx=(12, 0))

        self.progress = ctk.CTkProgressBar(
            status_group, width=260, height=8,
            progress_color=COLORS["success"],
            fg_color=COLORS["border"],
            corner_radius=4,
        )
        self.progress.pack(side="right")
        self.progress.set(0)

    # ================================================================
    # 业务逻辑
    # ================================================================
    def start_generate(self):
        self.stop_flag = False
        text = self.text_box.get("0.0", "end").strip()

        if not text or text == "请输入需要转换的文本...":
            messagebox.showwarning("提示", "请输入文本")
            return

        self.generate_btn.configure(state="disabled", text="⏳  生成中...")
        self.progress.set(0)
        voice, speed = self.voice_panel.get_config()
        threading.Thread(
            target=self.generate_worker, args=(text, voice, speed), daemon=True
        ).start()

    def stop_generate(self):
        self.stop_flag = True

    def generate_worker(self, text, voice, speed):
        wav_files = []

        try:
            self.update_status("正在分析文本结构...")
            segments = split_text(text)
            total = len(segments)
            self.update_status(f"文本拆分完成，共 {total} 段")

            for index, segment in enumerate(segments):
                if self.stop_flag:
                    self.update_status("任务已停止")
                    return

                self.update_status(f"正在生成语音 {index + 1}/{total}")
                wav = os.path.join(TEMP_DIR, f"segment_{index}.wav")
                self.tts.synthesize(segment, wav, voice)

                if speed != 1:
                    self.update_status(f"正在调整语速 {speed}x")
                    wav = self.audio.change_speed(wav, speed)

                wav_files.append(wav)
                self.update_progress((index + 1) / total)

            if self.stop_flag:
                self.update_status("任务已停止")
                return

            if not wav_files:
                self.update_status("没有生成任何音频片段")
                return

            self.update_status("正在合并音频...")
            merge_file = os.path.join(TEMP_DIR, "merge.wav")
            merge_file = self.audio.merge_wav(wav_files, merge_file)

            self.update_status("正在转换 MP3...")
            os.makedirs(OUTPUT_DIR, exist_ok=True)
            output = os.path.join(OUTPUT_DIR, generate_filename())
            self.audio.wav_to_mp3(merge_file, output)

            self._cleanup_temp(wav_files + [merge_file])

            self.update_status(f"✅ 生成完成 → {os.path.basename(output)}")
            self.progress.set(1)

        except Exception as e:
            self.update_status(f"❌ 生成失败: {e}")
            self._cleanup_temp(wav_files)

        finally:
            self.stop_flag = False
            self.after(0, lambda: self.generate_btn.configure(
                state="normal", text="▶  开始生成",
            ))

    def _cleanup_temp(self, wav_files):
        for wav in wav_files:
            try:
                if os.path.exists(wav):
                    os.remove(wav)
            except OSError:
                pass

    def update_words(self, event=None):
        text = self.text_box.get("0.0", "end").strip()
        count = len(text)
        self.after(0, lambda: self.word_count.configure(text=f"{count} 字"))

    def update_progress(self, value):
        self.after(0, lambda: self.progress.set(value))

    def update_status(self, text):
        self.after(0, lambda: self.status.configure(text=text))

    def _on_focus(self, event=None):
        if self.batch_panel is not None and self.batch_panel.winfo_exists():
            self.batch_panel.lift()

    def show_batch(self):
        if self.batch_panel is None or not self.batch_panel.winfo_exists():
            self.batch_panel = BatchPanel(self, self.voice_panel)
        self.batch_panel.deiconify()
        self.batch_panel.lift()
        self.batch_panel.focus()

    def show_theme(self):
        if self.theme_panel is None or not self.theme_panel.winfo_exists():
            self.theme_panel = ThemePanel(self)
        self.theme_panel.deiconify()
        self.theme_panel.lift()
        self.theme_panel.focus()

    def open_folder(self):
        os.startfile(OUTPUT_DIR)
