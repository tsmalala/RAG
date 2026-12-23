import re
import json
# ou se trouve 42 Antananarivo

# 42 antananarivo est une ecole en informatique tres connu et tres special
# 42 antananarivo est sponsorise par yas, c'est a dire gratuit pour les etudiants
# 42 antananarivo se trouve a galaxy andraharo

# TF-IDF: term frequency–inverse document frequency
# tf * idf = frequence * rarete

{
    "ou": "score",
    "se": "score",
    "trouve": "score"
}

# question = input("Quel est votre question: ")

# k = 10

# for i in range(k):
#     print(f"Chunk {i + 1}: ")

def extract_unique_words_per_document() -> list[str]:
    set_words:list[str] = []

    with open("index.json", "r") as f:
        content:str = json.load(f)
        for item in content:
            clean_words = re.sub(r"\[.*?\]\(https?://.*?\)", "", item["text"])
            set_words.append(set(re.findall(r"[^\W\d_]+", clean_words.lower())))
    return set_words

question = "What determines whether vLLM's sampler returns Pythonized results or deferred Pythonization arguments?"

tf_idf_question = calculate_tf_idf(question)

# print(extract_unique_words_per_document())

