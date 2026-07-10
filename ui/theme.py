# -*- coding: utf-8 -*-

import json
import os
import customtkinter as ctk  # type: ignore

APP_NAME = "Voice Studio"
WINDOW_SIZE = "1200x760"
CORNER_RADIUS = 12

THEME_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "theme.json")

FONT = {
    "title": ("Microsoft YaHei UI", 22, "bold"),
    "header": ("Microsoft YaHei UI", 15, "bold"),
    "normal": ("Microsoft YaHei UI", 13),
    "small": ("Microsoft YaHei UI", 11),
    "status": ("Microsoft YaHei UI", 12),
}

# ============================================================
# 预设配色方案
# ============================================================
PRESETS = {
    "深色 · 靛蓝": {
        "bg": "#0F0F0F", "panel": "#1A1A1A", "card": "#212121",
        "card_hover": "#2A2A2A", "primary": "#6366F1", "primary_hover": "#4F46E5",
        "success": "#10B981", "success_hover": "#059669",
        "danger": "#EF4444", "danger_hover": "#DC2626",
        "warning": "#F59E0B", "text": "#F1F5F9", "secondary": "#94A3B8",
        "border": "#2E2E2E", "accent": "#818CF8",
    },
    "深色 · 墨绿": {
        "bg": "#0A0F0A", "panel": "#141A14", "card": "#1C241C",
        "card_hover": "#253025", "primary": "#2DD4BF", "primary_hover": "#14B8A6",
        "success": "#4ADE80", "success_hover": "#22C55E",
        "danger": "#F87171", "danger_hover": "#EF4444",
        "warning": "#FBBF24", "text": "#ECFDF5", "secondary": "#6B7280",
        "border": "#1F2A1F", "accent": "#5EEAD4",
    },
    "深色 · 暖橙": {
        "bg": "#181410", "panel": "#221C16", "card": "#2A2119",
        "card_hover": "#342A20", "primary": "#F97316", "primary_hover": "#EA580C",
        "success": "#34D399", "success_hover": "#10B981",
        "danger": "#F87171", "danger_hover": "#EF4444",
        "warning": "#FBBF24", "text": "#FFF7ED", "secondary": "#9CA3AF",
        "border": "#3D2E1F", "accent": "#FB923C",
    },
    "深色 · 紫罗兰": {
        "bg": "#100E18", "panel": "#1A1625", "card": "#231F30",
        "card_hover": "#2D2738", "primary": "#A78BFA", "primary_hover": "#8B5CF6",
        "success": "#34D399", "success_hover": "#10B981",
        "danger": "#F87171", "danger_hover": "#EF4444",
        "warning": "#FBBF24", "text": "#F5F3FF", "secondary": "#9CA3AF",
        "border": "#2E2840", "accent": "#C4B5FD",
    },
    "浅色 · 天蓝": {
        "bg": "#F0F4F8", "panel": "#FFFFFF", "card": "#FFFFFF",
        "card_hover": "#F1F5F9", "primary": "#3B82F6", "primary_hover": "#2563EB",
        "success": "#10B981", "success_hover": "#059669",
        "danger": "#EF4444", "danger_hover": "#DC2626",
        "warning": "#F59E0B", "text": "#1E293B", "secondary": "#64748B",
        "border": "#E2E8F0", "accent": "#60A5FA",
    },
    "浅色 · 玫瑰": {
        "bg": "#FFF5F5", "panel": "#FFFFFF", "card": "#FFFFFF",
        "card_hover": "#FFF1F2", "primary": "#F43F5E", "primary_hover": "#E11D48",
        "success": "#10B981", "success_hover": "#059669",
        "danger": "#EF4444", "danger_hover": "#DC2626",
        "warning": "#F59E0B", "text": "#1E293B", "secondary": "#64748B",
        "border": "#FECDD3", "accent": "#FB7185",
    },
}


def load_theme():
    if os.path.exists(THEME_FILE):
        try:
            with open(THEME_FILE, encoding="utf-8") as f:
                data = json.load(f)
            if "preset" in data and data["preset"] in PRESETS:
                return PRESETS[data["preset"]]
            if "colors" in data:
                required = ["bg", "panel", "card", "primary", "success", "danger",
                            "text", "secondary", "border", "accent"]
                if all(k in data["colors"] for k in required):
                    return data["colors"]
        except (json.JSONDecodeError, KeyError):
            pass
    return PRESETS["深色 · 靛蓝"]


def save_theme(preset_name=None, custom_colors=None):
    data = {}
    if preset_name:
        data["preset"] = preset_name
    if custom_colors:
        data["colors"] = custom_colors
    with open(THEME_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


COLORS = load_theme()


def apply_colors(new_colors):
    """原子更新 COLORS，先填充再清理旧键，避免空窗期"""
    old_keys = list(COLORS.keys())
    COLORS.update(new_colors)        # 先写入新值
    for k in old_keys:               # 再删除旧键（不在新字典中的）
        if k not in new_colors:
            del COLORS[k]


_listeners = []


def add_listener(callback):
    if callback not in _listeners:
        _listeners.append(callback)


def remove_listener(callback):
    if callback in _listeners:
        _listeners.remove(callback)


def notify_listeners():
    for cb in _listeners:
        try:
            cb()
        except Exception as e:
            print(f"[theme] listener error: {e}")
