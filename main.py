import asyncio
import time
import os
import re
from googletrans import Translator, LANGUAGES

translator = Translator()

def CodeLang(lang):
    lang = lang.lower()
    if lang in LANGUAGES:
        return lang, LANGUAGES[lang]
    for code, name in LANGUAGES.items():
        if name.lower() == lang:
            return code, name
    return None, None

async def LangDetect(txt):
    result = await translator.detect(txt)   # у 4.0.2 треба await
    return result.lang, result.confidence

async def TransLate(text, lang):
    code, name = CodeLang(lang)
    if code is None:
        return "Помилка: мову не знайдено"
    result = await translator.translate(text, dest=code)  # теж await
    return result.text

async def translate_sentence(sentence, lang):
    return await TransLate(sentence, lang)

async def main():
    filename = "Steve_Jobs.txt"
    target_lang = "it"  # приклад: переклад на італійську

    if not os.path.exists(filename):
        print("Помилка читання файлу:", filename)
        return

    with open(filename, "r", encoding="utf-8") as f:
        txt = f.read()

    print("Файл:", filename)
    print("Кількість символів:", len(txt))

    sentences = re.split(r'(?<=[.!?])\s+', txt)
    print("Кількість речень:", len(sentences))

    # ---------- СИНХРОННИЙ ----------
    start = time.time()
    lang_code, conf = await LangDetect(txt)
    translation = await TransLate(txt, target_lang)
    end = time.time()

    source_lang_name = LANGUAGES.get(lang_code, "unknown")
    target_code, target_name = CodeLang(target_lang)

    print("\n=== СИНХРОННИЙ РЕЖИМ ===")
    print("Мова тексту:", source_lang_name)
    print("Код мови:", lang_code)
    print("Confidence:", conf)
    print("\nОРИГІНАЛЬНИЙ ТЕКСТ:\n")
    print(txt)
    print("\nМова перекладу:", target_name)
    print("Код мови:", target_code)
    print("\nПЕРЕКЛАД:\n")
    print(translation)
    print("\nЧас (синхронний):", round(end - start, 3), "сек")

    # ---------- АСИНХРОННИЙ ----------
    start_async = time.time()
    tasks = [translate_sentence(sentence, target_lang) for sentence in sentences]
    translations = await asyncio.gather(*tasks)
    end_async = time.time()

    print("\n=== АСИНХРОННИЙ РЕЖИМ ===")
    print("\nПереклад речень:\n")
    print(" ".join(translations))
    print("\nЧас (асинхронний):", round(end_async - start_async, 3), "сек")

if __name__ == "__main__":
    asyncio.run(main())
