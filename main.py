# -*- coding: utf-8 -*-
"""TTS V7 主入口"""

import customtkinter as ctk  # type: ignore

from ui.main_window import MainWindow

if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    app = MainWindow()
    app.mainloop()

# C:\Users\A\paddlespeech_env\Scripts\activate