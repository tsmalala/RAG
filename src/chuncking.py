import re
import json
from pathlib import Path

class Chunk:
    def __init__(self, text: str, src: str, index_start: int, index_end: int, id: int):
        self.text = text
        self.src = src
        self.index_start = index_start
        self.index_end = index_end
        self.id = id


def take_all_file() -> list[str]:
    md_files:list[str] = []

    p = Path("data/raw/vllm-0.10.1")
    for file in p.rglob("*.md"):
        md_files.append(str(file))
    return md_files

def read_file(list_files: list[str]) -> list[Chunk]:
    i = 0
    chunks: list[Chunk] = []
    max_length: int = 2000
    pattern = re.compile(r'\[[^\]]+\]\([^)]+\)')

    for path in list_files:
        with open(path, "r", encoding="utf-8") as file:
            content: str = file.read()
        links = list(pattern.finditer(content))

        index_start = 0

        while index_start < len(content):
            index_end = min(index_start + max_length, len(content))
            while (
                index_end > index_start
                and index_end < len(content)
                and content[index_end - 1] not in (" ", "\n")
            ):
                index_end -= 1
            if index_end == index_start:
                index_end = min(index_start + max_length, len(content))
            for match in links:
                if match.start() < index_end < match.end():
                    index_end = match.start()
                    break
            if index_end <= index_start:
                index_end = min(index_start + max_length, len(content))

            chunk_text = content[index_start:index_end]

            chunks.append(
                Chunk(chunk_text, path, index_start, index_end, i)
            )
            i += 1
            index_start = index_end

    return chunks


def save_chunks(chunks: list[Chunk]) -> None:
    with open("index.json", "w", encoding="utf-8") as file:
        json.dump([chunk.__dict__ for chunk in chunks],
                  file,
                  indent=4,
                  ensure_ascii=False
                  )


if __name__ == "__main__":
    list_files = take_all_file()
    chunks = read_file(list_files)
    save_chunks(chunks)
