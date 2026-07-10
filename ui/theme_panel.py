# -*- coding: utf-8 -*-

import traceback
import customtkinter as ctk  # type: ignore
from tkinter import colorchooser

from ui.theme import PRESETS, COLORS, FONT, CORNER_RADIUS, save_theme, apply_colors


class ThemePanel(ctk.CTkToplevel):

    def __init__(self, master):
        super().__init__(master)

        self.title("主题设置")
        self.geometry("640x520")
        self.minsize(500, 420)
        self.configure(fg_color=COLORS["panel"])
        self.transient(master)
        self.protocol("WM_DELETE_WINDOW", self.withdraw)

        self.custom_colors = dict(COLORS)
        self._build_ui()

    def _build_ui(self):
        # 标题
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 8))
        ctk.CTkLabel(
            header, text="🎨 主题设置",
            font=FONT["header"], text_color=COLORS["text"],
        ).pack(side="left")

        # 预设方案
        preset_frame = ctk.CTkFrame(
            self, fg_color=COLORS["card"], corner_radius=CORNER_RADIUS,
        )
        preset_frame.pack(fill="x", padx=24, pady=(4, 8))

        ctk.CTkLabel(
            preset_frame, text="预设方案",
            font=FONT["normal"], text_color=COLORS["text"],
        ).pack(padx=18, pady=(14, 8), anchor="w")

        preset_grid = ctk.CTkFrame(preset_frame, fg_color="transparent")
        preset_grid.pack(padx=14, pady=(0, 14), fill="x")

        row = 0
        col = 0
        for name, scheme in PRESETS.items():
            is_light = self._is_light(scheme["bg"])
            btn = ctk.CTkButton(
                preset_grid,
                text=name,
                width=140, height=36,
                font=FONT["small"],
                fg_color=scheme["primary"],
                hover_color=scheme["primary_hover"],
                text_color="#1E293B" if is_light else "#FFFFFF",
                corner_radius=8,
                command=lambda n=name: self._apply_preset(n),
            )
            btn.grid(row=row, column=col, padx=4, pady=4)
            col += 1
            if col >= 3:
                col = 0
                row += 1

        # 自定义颜色
        custom_frame = ctk.CTkFrame(
            self, fg_color=COLORS["card"], corner_radius=CORNER_RADIUS,
        )
        custom_frame.pack(fill="both", expand=True, padx=24, pady=(4, 12))

        ctk.CTkLabel(
            custom_frame, text="自定义颜色",
            font=FONT["normal"], text_color=COLORS["text"],
        ).pack(padx=18, pady=(14, 6), anchor="w")

        ctk.CTkLabel(
            custom_frame, text="点击色块选择颜色",
            font=FONT["small"], text_color=COLORS["secondary"],
        ).pack(padx=18, pady=(0, 8), anchor="w")

        self.color_pickers = {}
        picker_grid = ctk.CTkFrame(custom_frame, fg_color="transparent")
        picker_grid.pack(padx=14, pady=(0, 8), fill="x")

        keys = [
            ("bg", "背景"), ("panel", "面板"), ("card", "卡片"),
            ("primary", "主色"), ("success", "成功"), ("danger", "危险"),
            ("text", "文字"), ("secondary", "副文字"), ("border", "边框"),
            ("accent", "强调"),
        ]

        r = 0
        c = 0
        for key, label_text in keys:
            row_frame = ctk.CTkFrame(picker_grid, fg_color="transparent")
            row_frame.grid(row=r, column=c, padx=6, pady=4, sticky="w")

            color = self.custom_colors.get(key, "#888888")

            color_btn = ctk.CTkButton(
                row_frame, text="",
                width=28, height=28,
                fg_color=color,
                hover_color=color,
                corner_radius=6,
                border_width=1,
                border_color=COLORS["border"],
                command=lambda k=key: self._pick_color(k),
            )
            color_btn.pack(side="left", padx=(0, 8))
            self.color_pickers[key] = color_btn

            ctk.CTkLabel(
                row_frame, text=label_text,
                font=FONT["small"], text_color=COLORS["secondary"], width=40,
            ).pack(side="left")

            c += 1
            if c >= 2:
                c = 0
                r += 1

        # 底部按钮
        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack(fill="x", padx=24, pady=(0, 16))

        ctk.CTkButton(
            btn_row, text="重置默认", width=100, height=34,
            font=FONT["small"],
            fg_color=COLORS["card"],
            hover_color=COLORS["card_hover"],
            border_color=COLORS["border"],
            border_width=1,
            corner_radius=8,
            text_color=COLORS["text"],
            command=self._reset_default,
        ).pack(side="left")

        ctk.CTkButton(
            btn_row, text="应用自定义", width=120, height=34,
            font=FONT["small"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            corner_radius=8,
            command=self._apply_custom,
        ).pack(side="right")

    def _apply_preset(self, name):
        scheme = PRESETS[name]
        self.custom_colors = dict(scheme)
        self._update_pickers()
        save_theme(preset_name=name)
        self._refresh_main_ui(scheme)

    def _pick_color(self, key):
        current = self.custom_colors.get(key, "#888888")
        color = colorchooser.askcolor(
            color=current, title=f"选择颜色 - {key}", parent=self,
        )
        if color and color[1]:
            self.custom_colors[key] = color[1]
            self.color_pickers[key].configure(fg_color=color[1], hover_color=color[1])
            # 实时预览：立即应用颜色
            apply_colors(self.custom_colors)
            self._refresh_main_ui(self.custom_colors)

    def _apply_custom(self):
        save_theme(custom_colors=self.custom_colors)

    def _reset_default(self):
        default = list(PRESETS.values())[0]
        self.custom_colors = dict(default)
        self._update_pickers()
        save_theme(preset_name="深色 · 靛蓝")
        self._refresh_main_ui(default)

    def _refresh_main_ui(self, new_colors):
        """应用颜色并通知主窗口刷新（不重建 theme_panel 自身）"""
        apply_colors(new_colors)
        # 直接调用主窗口的重建方法，跳过 theme_panel 的重建
        master = self.master
        if master:
            try:
                master.configure(fg_color=new_colors["bg"])
                master.create_ui()
                # 重建 batch_panel（如果打开着）
                if master.batch_panel and master.batch_panel.winfo_exists():
                    from ui.batch_panel import BatchPanel
                    master.batch_panel.destroy()
                    master.batch_panel = BatchPanel(master, master.voice_panel)
            except Exception as e:
                print(f"[theme] refresh main ui error: {e}")
                traceback.print_exc()

    @staticmethod
    def _is_light(hex_color):
        hex_color = hex_color.lstrip("#")
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        return (0.299 * r + 0.587 * g + 0.114 * b) > 128

    def _update_pickers(self):
        for key, btn in self.color_pickers.items():
            c = self.custom_colors.get(key, "#888888")
            btn.configure(fg_color=c, hover_color=c)
