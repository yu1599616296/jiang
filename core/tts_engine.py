# -*- coding: utf-8 -*-

import logging

from paddlespeech.cli.tts.infer import TTSExecutor  # type: ignore


from config import LOG_DIR

logging.basicConfig(
    filename=f"{LOG_DIR}/tts.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)


class TTSEngine:

    def __init__(self):

        self.models = {}

    def get_model(self, model_name):
        """
        模型缓存
        """

        if model_name not in self.models:

            logging.info(f"load model:{model_name}")

            self.models[model_name] = TTSExecutor()

        return self.models[model_name]

    def synthesize(self, text, output, voice_config):
        """
        单段语音生成
        """

        tts = self.get_model(voice_config["am"])

        params = {
            "text": text,
            "output": output,
            "am": voice_config["am"],
            "voc": voice_config["voc"],
        }

        if voice_config["multi_speaker"]:

            params["spk_id"] = voice_config["spk_id"]

        logging.info(f"generate:{output}")

        tts(**params)

        return output
