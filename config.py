import os


class Config:

    SECRET_KEY = "your-secret-key"

    MONGO_URI = "mongodb://localhost:27017/carpenter_site"

    UPLOAD_FOLDER = "uploads"

    ALLOWED_EXTENSIONS = {
        "png",
        "jpg",
        "jpeg",
        "webp",
        "gif"
    }