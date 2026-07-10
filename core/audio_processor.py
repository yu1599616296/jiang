# -*- coding: utf-8 -*-

import os
import subprocess

from config import AUDIO_CONFIG, TEMP_DIR


class AudioProcessor:

    def __init__(self):
        pass

    def run_ffmpeg(self, command):
        result = subprocess.run(
            command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
        )
        if result.returncode != 0:
            raise RuntimeError(result.stderr)

    def change_speed(self, input_file, speed):
        if speed == 1:
            return input_file

        output = os.path.join(TEMP_DIR, f"speed_{os.path.basename(input_file)}")
        cmd = [
            "ffmpeg", "-i", input_file,
            "-filter:a", f"atempo={speed}",
            output, "-y",
        ]
        self.run_ffmpeg(cmd)
        return output

    def merge_wav(self, files, output):
        """合并多个 wav 文件"""
        if not files:
            raise RuntimeError("没有音频文件")

        if len(files) == 1:
            cmd = ["ffmpeg", "-i", files[0], output, "-y"]
            self.run_ffmpeg(cmd)
            return output

        concat_file = os.path.join(TEMP_DIR, "concat.txt")
        with open(concat_file, "w", encoding="utf-8") as f:
            for item in files:
                path = item.replace("\\", "/")
                f.write(f"file '{path}'\n")

        cmd = [
            "ffmpeg", "-f", "concat", "-safe", "0",
            "-i", concat_file, "-ar", "24000", "-ac", "1",
            output, "-y",
        ]
        self.run_ffmpeg(cmd)

        # 清理 concat 列表文件
        try:
            os.remove(concat_file)
        except OSError:
            pass

        return output

    def wav_to_mp3(self, wav, mp3):
        """wav 转 mp3"""
        cmd = [
            "ffmpeg", "-i", wav,
            "-codec:a", "libmp3lame",
            "-b:a", AUDIO_CONFIG["bitrate"],
            mp3, "-y",
        ]
        self.run_ffmpeg(cmd)
        return mp3
