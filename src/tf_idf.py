import re
import json
import math
from collections import Counter


def get_clean_words(item: str) -> str:

    clean_words = re.sub(r"\[.*?\]\(https?://.*?\)", "", item)
    return re.findall(r"[^\W\d_]+", clean_words.lower())

def extract_unique_words_all_document(question: str = None) -> list[str]:
    set_all_doc = set()

    if not question:
        with open("index.json", "r") as f:
            content:str = json.load(f)
        for item in content:
            words = set(get_clean_words(item["text"]))
            set_all_doc.update(words)
    else:
        words = set(get_clean_words(question))
        set_all_doc.update(words)
    return set_all_doc

def check_word_in_doc(all_word) -> dict[str, int]:
    data: dict[str, int] = {}

    with open("index.json", "r") as f:
        content = json.load(f)

    for item in content:
        item["text"] = get_clean_words(item["text"])

    for word in all_word:
        data[word] = 0
    
        for item in content:
            if word in item["text"]:
                data[word] += 1
    return data

def calculate_tf() -> dict[int, dict[str, float]]:
    data: dict[str, float] = {}
    final_result: dict[dict[str, float]] = {}
    all_words: list[str] = extract_unique_words_all_document()

    with open("index.json", "r") as file:
        content = json.load(file)

    for item in content:
        text = item["text"]
        doc_id = item["id"]
        input_splited: list[str] = get_clean_words(text)

        data = Counter(input_splited)

        tf_result: dict[str, float] = {}

        for word in all_words:
            for key, value in data.items():
                tf = 0
                if key == word:
                    tf = value / len(input_splited)
                    tf_result[word] = tf
                    break
                tf_result[word] = tf
        final_result[doc_id] = tf_result
    return final_result

def calculate_tf_question(question: str) -> dict[str, float]:
    data: dict[str, float] = {}
    final_result: dict[str, float] = {}
    all_words: list[str] = extract_unique_words_all_document(question)

    input_splited: list[str] = get_clean_words(question)

    data = Counter(input_splited)

    tf_result: dict[str, float] = {}

    for word in all_words:
        for key, value in data.items():
            tf = 0
            if key == word:
                tf = value / len(input_splited)
                tf_result[word] = tf
                break
            tf_result[word] = tf
    final_result.update(tf_result)
    return final_result

def calculate_idf() -> dict[str, float]:
    data_result: dict[str, float] = {}

    with open("index.json", "r") as file:
        nb_document = len(json.load(file))

    unique_words = extract_unique_words_all_document()
    data = check_word_in_doc(unique_words)

    for word in unique_words:
        result = math.log(nb_document / data[word])
        data_result[word] = result
    return data_result


def calculate_tf_idf(question: str = None) -> dict[int, dict[str, float]]:
    data_idf = calculate_idf()
    data_tf = {}

    if question is None:
        result_data: dict[int, dict[str, float]] = {}
        data_tf: dict[dict[str, float]] = calculate_tf()
        for key, tf_value in data_tf.items():
            tf_idf: dict[str, float] = {}
            for word in tf_value:
                tf_idf[word] = tf_value[word] * data_idf[word]
            result_data[key] = tf_idf
        return result_data
    else:
        data_tf = calculate_tf_question(question)
        tf_idf: dict[str, float] = {}
        for word in data_tf:
            tf_idf[word] = data_tf[word] * data_idf.get(word, 0)
        return tf_idf

# if __name__ == "__main__":
#     question:str = "What determines whether vLLM's sampler returns Pythonized results or deferred Pythonization arguments?"

#     calculate_tf_idf(question)
