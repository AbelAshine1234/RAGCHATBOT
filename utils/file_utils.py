import os

UPLOAD_FOLDER = "uploads"

def save_pdf(file):
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)

    return filepath