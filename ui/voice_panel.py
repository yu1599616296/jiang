# -*- coding: utf-8 -*-

import customtkinter as ctk  # type: ignore

from config import VOICE_CONFIG, SPEED_RANGE
from ui.theme import COLORS, FONT


class VoicePanel(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.voice_var = ctk.StringVar(value=list(VOICE_CONFIG.keys())[0])
        self.speed_value = 1.0
        self.create_ui()

    def create_ui(self):
        # 标题
        ctk.CTkLabel(
            self, text="🎤 音色设置",
            font=FONT["header"], text_color=COLORS["text"],
        ).pack(padx=24, pady=(20, 5), anchor="w")

        ctk.CTkLabel(
            self, text="选择语音音色",
            font=FONT["small"], text_color=COLORS["secondary"],
        ).pack(padx=24, pady=(0, 12), anchor="w")

        # 音色选择
        self.voice_box = ctk.CTkComboBox(
            self, values=list(VOICE_CONFIG.keys()),
            variable=self.voice_var, width=230,
            font=FONT["normal"],
            dropdown_font=FONT["normal"],
            fg_color=COLORS["card"],
            border_color=COLORS["border"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["card"],
            dropdown_hover_color=COLORS["card_hover"],
            dropdown_text_color=COLORS["text"],
            text_color=COLORS["text"],
        )
        self.voice_box.pack(padx=24, pady=6)

        # 分隔线
        ctk.CTkFrame(self, height=1, fg_color=COLORS["border"]).pack(
            fill="x", padx=24, pady=(18, 14),
        )

        # 语速
        speed_header = ctk.CTkFrame(self, fg_color="transparent")
        speed_header.pack(fill="x", padx=24, pady=(0, 4))

        ctk.CTkLabel(
            speed_header, text="⚡ 语速",
            font=FONT["header"], text_color=COLORS["text"],
        ).pack(side="left")

        self.speed_text = ctk.CTkLabel(
            speed_header, text="1.0x",
            font=("Microsoft YaHei UI", 18, "bold"),
            text_color=COLORS["accent"],
        )
        self.speed_text.pack(side="right")

        self.speed_slider = ctk.CTkSlider(
            self,
            from_=SPEED_RANGE["min"],
            to=SPEED_RANGE["max"],
            number_of_steps=30,
            command=self.change_speed,
            progress_color=COLORS["primary"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            fg_color=COLORS["border"],
            height=6,
        )
        self.speed_slider.set(1.0)
        self.speed_slider.pack(padx=24, pady=(2, 8), fill="x")

        # 语速范围提示
        hint = ctk.CTkFrame(self, fg_color="transparent")
        hint.pack(fill="x", padx=24)
        ctk.CTkLabel(
            hint, text="0.5x", font=FONT["small"],
            text_color=COLORS["secondary"],
        ).pack(side="left")
        ctk.CTkLabel(
            hint, text="2.0x", font=FONT["small"],
            text_color=COLORS["secondary"],
        ).pack(side="right")

    def change_speed(self, value):
        self.speed_value = round(value, 2)
        self.speed_text.configure(text=f"{self.speed_value}x")

    def get_config(self):
        return (VOICE_CONFIG[self.voice_var.get()], self.speed_value)
