# -*- coding: utf-8 -*-

import os
import re

from core.tts_engine import TTSEngine
from core.text_splitter import split_text
from core.audio_processor import AudioProcessor

from config import TEMP_DIR


class BatchManager:

    def __init__(self):
        self.tts = TTSEngine()
        self.audio = AudioProcessor()
        self.stop_flag = False

    def stop(self):
        self.stop_flag = True

    @staticmethod
    def _detect_encoding(file_path):
        """自动检测文件编码，优先尝试常见中文编码"""
        encodings = ["utf-8", "gbk", "gb2312", "gb18030", "latin-1"]
        for enc in encodings:
            try:
                with open(file_path, encoding=enc) as f:
                    f.read()
                return enc
            except (UnicodeDecodeError, UnicodeError):
                continue
        return "utf-8"

    def load_text_lines(self, file_path):
        """读取 txt 文件，每行一个文本，自动检测编码"""
        encoding = self._detect_encoding(file_path)
        with open(file_path, encoding=encoding) as f:
            lines = [line.strip() for line in f if line.strip()]
        return lines

    def convert_file(
        self, input_file, output_dir, voice_config, speed=1.0,
        callback=None, line_callback=None
    ):
        """按行转换：每一行生成一个独立的 mp3 文件"""
        self.stop_flag = False

        lines = self.load_text_lines(input_file)
        total = len(lines)
        output_files = []

        os.makedirs(output_dir, exist_ok=True)

        for index, line in enumerate(lines):
            if self.stop_flag:
                break

            if line_callback:
                line_callback(index, total, line[:30])

            # 每一行作为独立文本，按句子切分后生成音频
            segments = split_text(line)
            wav_files = []

            for seg_idx, segment in enumerate(segments):
                if self.stop_flag:
                    break

                wav = os.path.join(TEMP_DIR, f"batch_{index}_{seg_idx}.wav")
                self.tts.synthesize(segment, wav, voice_config)

                if speed != 1.0:
                    wav = self.audio.change_speed(wav, speed)

                wav_files.append(wav)

            if self.stop_flag or not wav_files:
                continue

            # 合并该行的所有片段
            merged = os.path.join(TEMP_DIR, f"batch_merge_{index}.wav")
            self.audio.merge_wav(wav_files, merged)

            # 输出文件名：行号
            safe_name = re.sub(r'[\\/:*?"<>|]', '_', line[:20])
            output_file = os.path.join(output_dir, f"{index + 1:04d}_{safe_name}.mp3")
            self.audio.wav_to_mp3(merged, output_file)
            output_files.append(output_file)

            # 清理临时文件
            self._cleanup_temp(wav_files + [merged])

            if callback:
                callback(int((index + 1) / total * 100))

        return output_files

    @staticmethod
    def _cleanup_temp(files):
        for f in files:
            try:
                if os.path.exists(f):
                    os.remove(f)
            except OSError:
                pass
