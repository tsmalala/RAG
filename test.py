
import ast
import json


class Chunk:
    def __init__(self,chunk_id: int,file: str,class_name: str,function_name: str,code: str, index_start: int, index_end: int):
        self.chunk_id = chunk_id
        self.file = file
        self.class_name = class_name
        self.function_name = function_name
        self.code = code
        self.index_start = index_start
        self.index_end = index_start

def split_code_into_chunks(source, file, index_start, class_name="", function_name=""):
    chunks = []
    current_code = ""
    current_start = index_start
    current_line = index_start

    if not source:
        return chunks

    lines = source.splitlines(keepends=True)

    for line in lines:

        if len(current_code) + len(line) > 2000:

            if current_code:
                chunks.append(
                    Chunk(
                        chunk_id=0,
                        file=file,
                        class_name=class_name,
                        function_name=function_name,
                        code=current_code,
                        index_start=current_start,
                        index_end=current_line - 1
                    )
                )

            current_code = ""
            current_start = current_line

        current_code += line
        current_line += 1

    if current_code:
        chunks.append(
            Chunk(
                chunk_id=0,
                file=file,
                class_name=class_name,
                function_name=function_name,
                code=current_code,
                index_start=current_start,
                index_end=current_line
            )
        )

    return chunks


def get_function_name_and_parameters(node, code, file, class_name=""):
    chunks = []

    for element in node.body:

        if isinstance(element, (ast.FunctionDef, ast.AsyncFunctionDef)):

            function_code = ast.get_source_segment(code, element)

            chunks.extend(
                split_code_into_chunks(
                    function_code,
                    file,
                    index_start=element.lineno,
                    class_name=class_name,
                    function_name=element.name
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

            chunks.extend(
                split_code_into_chunks(
                    function_code,
                    file,
                    index_start=node.lineno,
                    class_name="",
                    function_name=node.name
                )
            )

    return chunks

def take_global_code(tree, code, file) -> list[Chunk]:
    chunks = []
    current_start = None
    current_end = None
    current_code = ""

    for node in tree.body:

        if isinstance(node, (
            ast.FunctionDef,
            ast.AsyncFunctionDef,
            ast.ClassDef,
            ast.Import,
            ast.ImportFrom
        )):
            continue

        source = ast.get_source_segment(code, node)

        if source:
            if len(current_code) + len(source) > 2000:

                if current_code:
                    chunks.append(Chunk(
                        chunk_id=0,
                        code=current_code,
                        file=file,
                        class_name="",
                        function_name="",
                        index_start=current_start,
                        index_end=current_end
                    ))

                current_code = ""
                current_start = None

            if current_start is None:
                current_start = node.lineno
            current_code += source + "\n"
            current_end = node.end_lineno

    if current_code:
        chunks.append(Chunk(
            chunk_id=0,
            code=current_code,
            file=file,
            class_name="",
            function_name="",
            index_start=current_start,
            index_end= current_end
        ))

    chunks.extend(get_class_content(tree, code, file))
    chunks.extend(get_independent_functions(tree, code, file))

    return chunks

if __name__ == "__main__":

    file_path = "data/raw/vllm-0.10.1/setup.py"

    with open(file_path, "r", encoding="utf-8") as f:
        code = f.read()

    tree = ast.parse(code)
    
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

