
import ast
import json


class Chunk:
    def __init__(self,chunk_id: int,file: str,class_name: str,function_name: str,code: str):
        self.chunk_id = chunk_id
        self.file = file
        self.class_name = class_name
        self.function_name = function_name
        self.code = code


def get_function_name_and_parameters(node, code, file, class_name=""):
    chunks = []

    for element in node.body:
        if isinstance(element, (ast.FunctionDef)):

            function_code = ast.get_source_segment(code, element)

            chunks.append(
                Chunk(
                    chunk_id=0,
                    file=file,
                    class_name=class_name,
                    function_name=element.name,
                    code=function_code
                )
            )

    return chunks


def get_class_content(tree, code, file):
    chunks = []

    for node in tree.body:

        if isinstance(node, ast.ClassDef):

            class_chunks = get_function_name_and_parameters(
                node, code, file, node.name
            )

            chunks.extend(class_chunks)

    return chunks


def get_independent_functions(tree, code, file):
    chunks = []

    for node in tree.body:

        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):

            function_code = ast.get_source_segment(code, node)

            chunks.append(
                Chunk(
                    chunk_id=0,
                    file=file,
                    class_name="",
                    function_name=node.name,
                    code=function_code
                )
            )

    return chunks

def take_global_code(tree, code, file) -> list[Chunk]:
    chunks = []

    for node in tree.body:

        if not isinstance(node, (
            ast.FunctionDef,
            ast.AsyncFunctionDef,
            ast.ClassDef,
            ast.Import,
            ast.ImportFrom
        )):
            chunks.append(Chunk(
                chunk_id=0,
                code=ast.get_source_segment(code, node),
                file=file,
                class_name="",
                function_name=""
            ))

        elif isinstance(node, ast.ClassDef):
            chunks.extend(get_class_content(node, code, file))

        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            chunks.extend(get_independent_functions(node, code, file))

    return chunks

if __name__ == "__main__":

    file_path = "data/raw/vllm-0.10.1/setup.py"

    with open(file_path, "r", encoding="utf-8") as f:
        code = f.read()

    tree = ast.parse(code)

    # class_chunks = get_class_content(tree, code, file_path)

    # independent_chunks = get_independent_functions(tree, code, file_path)

    # chunks = class_chunks + independent_chunks
    
    chunks = take_global_code(tree, code, file_path)

    for index, chunk in enumerate(chunks):
        chunk.chunk_id = index

    with open("index.json", "w", encoding="utf-8") as file:
        json.dump(
            [chunk.__dict__ for chunk in chunks],
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"Nombre total de chunks : {len(chunks)}")

    # print(data)
