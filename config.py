# -*- coding: utf-8 -*-

import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

OUTPUT_DIR = os.path.join(BASE_DIR, "output")
TEMP_DIR = os.path.join(BASE_DIR, "temp")
LOG_DIR = os.path.join(BASE_DIR, "logs")

for path in [OUTPUT_DIR, TEMP_DIR, LOG_DIR]:
    os.makedirs(path, exist_ok=True)


# 文本分段最大长度
MAX_TEXT_LENGTH = 400


# 音频配置
AUDIO_CONFIG = {"sample_rate": 24000, "bitrate": "192k", "format": "mp3"}


# 语速范围
SPEED_RANGE = {"min": 0.5, "max": 2.0, "default": 1.0}


# PaddleSpeech音色配置
VOICE_CONFIG = {
    "中文女声-标准": {
        "am": "fastspeech2_csmsc",
        "voc": "pwgan_csmsc",
        "spk_id": 0,
        "multi_speaker": False,
        "desc": "标准女声，音质清晰",
    },
    "中文-说话人0": {
        "am": "fastspeech2_aishell3",
        "voc": "pwgan_aishell3",
        "spk_id": 0,
        "multi_speaker": True,
        "desc": "女声A",
    },
    "中文-说话人1": {
        "am": "fastspeech2_aishell3",
        "voc": "pwgan_aishell3",
        "spk_id": 1,
        "multi_speaker": True,
        "desc": "女声B",
    },
    "中文-说话人5": {
        "am": "fastspeech2_aishell3",
        "voc": "pwgan_aishell3",
        "spk_id": 5,
        "multi_speaker": True,
        "desc": "女声C",
    },
    "中文-说话人10": {
        "am": "fastspeech2_aishell3",
        "voc": "pwgan_aishell3",
        "spk_id": 10,
        "multi_speaker": True,
        "desc": "女声D",
    },
    "中文-说话人20": {
        "am": "fastspeech2_aishell3",
        "voc": "pwgan_aishell3",
        "spk_id": 20,
        "multi_speaker": True,
        "desc": "男声A",
    },
    "中文-说话人30": {
        "am": "fastspeech2_aishell3",
        "voc": "pwgan_aishell3",
        "spk_id": 30,
        "multi_speaker": True,
        "desc": "男声B",
    },
    "中文-说话人50": {
        "am": "fastspeech2_aishell3",
        "voc": "pwgan_aishell3",
        "spk_id": 50,
        "multi_speaker": True,
        "desc": "男声C",
    },
    "中文-说话人80": {
        "am": "fastspeech2_aishell3",
        "voc": "pwgan_aishell3",
        "spk_id": 80,
        "multi_speaker": True,
        "desc": "女声E",
    },
    "中文-说话人100": {
        "am": "fastspeech2_aishell3",
        "voc": "pwgan_aishell3",
        "spk_id": 100,
        "multi_speaker": True,
        "desc": "女声F",
    },
    "中文-说话人120": {
        "am": "fastspeech2_aishell3",
        "voc": "pwgan_aishell3",
        "spk_id": 120,
        "multi_speaker": True,
        "desc": "男声D",
    },
    "中文-说话人150": {
        "am": "fastspeech2_aishell3",
        "voc": "pwgan_aishell3",
        "spk_id": 150,
        "multi_speaker": True,
        "desc": "女声G",
    },
    "中文-说话人170": {
        "am": "fastspeech2_aishell3",
        "voc": "pwgan_aishell3",
        "spk_id": 170,
        "multi_speaker": True,
        "desc": "男声E",
    },
}


def generate_filename(ext="mp3"):
    """按 voice + 顺序编号生成文件名，如 voice001.mp3"""
    max_num = 0
    pattern = re.compile(r"^voice(\d+)\.\w+$")

    if os.path.isdir(OUTPUT_DIR):
        for name in os.listdir(OUTPUT_DIR):
            match = pattern.match(name)
            if match:
                num = int(match.group(1))
                if num > max_num:
                    max_num = num

    return f"voice{max_num + 1:03d}.{ext}"
