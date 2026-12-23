import math
from tf_idf import calculate_tf_idf
# ou se trouve 42 Antananarivo

# 42 antananarivo est une ecole en informatique tres connu et tres special
# 42 antananarivo est sponsorise par yas, c'est a dire gratuit pour les etudiants
# 42 antananarivo se trouve a galaxy andraharo

# TF-IDF: term frequency–inverse document frequency
# tf * idf = frequence * rarete

# question = input("Quel est votre question: ")

k = 10

def calculate_dividend(tf_idf_question: dict[str, float],
                       tf_idf_doc: dict[int, dict[str, float]]
                       ) -> dict[int, float]:
    result: dict[int, float] = {}
    for id, data in tf_idf_doc.items():
        dividend: int = 0

        for key, value in data.items():
            if key in tf_idf_question:
                dividend += value * tf_idf_question[key]
        result[id] = dividend
    return result

def calculate_diviser(tf_idf_question: dict[str, float],
                      tf_idf_doc: dict[int, dict[str, float]]
                      ) -> dict[int, float]:

    diviser_result: dict[int, float] = {}

    question_norm = math.sqrt(
        sum(x ** 2 for x in tf_idf_question.values())
    )

    for id, data in tf_idf_doc.items():
        doc_norm = math.sqrt(
            sum(x ** 2 for x in data.values())
        )

        diviser_result[id] = question_norm * doc_norm

    return diviser_result

def cosine_similarity(tf_idf_question: dict[str, float],
                      tf_idf_doc: dict[int, dict[str, float]]
                      ) -> dict[str, float]:
    dividend: dict[int, float] = calculate_dividend(tf_idf_question, tf_idf_doc)
    diviser: dict[int, float] = calculate_diviser(tf_idf_question, tf_idf_doc)
    cosine_similarity: dict[int, float] = {}

    for id, value in diviser.items():
        if value != 0:
            cosine_similarity[id] = dividend[id] / value
        else:
            cosine_similarity[id] = 0.0

    return cosine_similarity



if __name__ == "__main__":

    import json
    with open("datasets_public/public/AnsweredQuestions/dataset_docs_public.json", "r") as f:
        questions = json.loads(f.read())
    with open("index.json", "r") as f:
        chunks = json.loads(f.read())

    truth = 0
    i = 0
    tf_idf_doc: dict[int, dict[str, float]] = calculate_tf_idf()
    for q in questions["rag_questions"]:
        print(f"Processing question {i}")
        i += 1
        question:str = q["question"]

        tf_idf_question: dict[str, float] = calculate_tf_idf(question)

        result = cosine_similarity(tf_idf_question, tf_idf_doc)

        top_k = sorted(result.items(), key=lambda x: x[1], reverse=True)[:k]
        j = 0
        for id in top_k:
            j += 1
            if chunks[id[0]]["src"] == q["sources"][0]["file_path"]:
                truth += 1
                print(f"True retrieve, rank {j} id: {id[0]} score: {id[1]}")
                break
        print()
    print(f"{truth}/{len(questions["rag_questions"])}")