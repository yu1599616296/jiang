# -*- coding: utf-8 -*-

import re

from config import MAX_TEXT_LENGTH


def clean_text(text):
    """
    文本清理
    """

    if not text:
        return ""

    text = text.replace("\n", "")
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[#@$%^*_+=<>]", "", text)

    return text.strip()


def split_text(text, max_length=MAX_TEXT_LENGTH):
    """
    智能文本分段

    优先：
    1. 。！？；
    2. ，、
    3. 固定长度
    """

    text = clean_text(text)

    if len(text) <= max_length:
        return [text]

    result = []
    current = ""

    sentences = re.split(r"([。！？；!?])", text)

    for i in range(0, len(sentences), 2):

        sentence = sentences[i]

        if i + 1 < len(sentences):
            sentence += sentences[i + 1]

        if len(current) + len(sentence) <= max_length:
            current += sentence

        else:

            if current:
                result.append(current.strip())

            if len(sentence) > max_length:

                parts = re.split(r"([，、,])", sentence)

                temp = ""

                for part in parts:

                    if len(temp) + len(part) <= max_length:
                        temp += part

                    else:

                        if temp:
                            result.append(temp.strip())

                        temp = part

                if temp:
                    current = temp

            else:
                current = sentence

    if current:
        result.append(current.strip())

    return [item for item in result if item]
