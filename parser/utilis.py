import os

def get_all_files(folder):
    files = []
    for file in os.listdir(folder):
        if file.endswith((".pdf", ".docx")):
            files.append(os.path.join(folder, file))
    return files