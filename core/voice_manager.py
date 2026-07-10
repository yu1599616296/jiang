# -*- coding: utf-8 -*-

import os


from core.tts_engine import TTSEngine


from config import TEMP_DIR


class VoiceManager:

    def __init__(self):

        self.tts = TTSEngine()

    def generate_sample(self, text, voice_config, output):

        return self.tts.synthesize(text, output, voice_config)

    def explore_spk(self, start, end, base_config, text="你好，这是声音测试"):

        results = []

        for spk_id in range(start, end + 1):

            config = base_config.copy()

            config["spk_id"] = spk_id

            config["multi_speaker"] = True

            output = os.path.join(TEMP_DIR, f"spk_{spk_id}.wav")

            self.tts.synthesize(text, output, config)

            results.append(output)

        return results
