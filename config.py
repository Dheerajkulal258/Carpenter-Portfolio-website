import os


class Config:

    SECRET_KEY = os.environ.get("SECRET_KEY", "your-secret-key")

    MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/carpenter_site")

    UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", "/tmp")

    ALLOWED_EXTENSIONS = {
        "png",
        "jpg",
        "jpeg",
        "webp",
        "gif"
    }