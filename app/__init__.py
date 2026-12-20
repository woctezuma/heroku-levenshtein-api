from flask import Flask
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_cors import CORS

app = Flask(__name__)
CORS(
    app,
    resources={
        r"/(?:find|lv|levenshtein|dl|difflib)/?": {
            "origins": ["https://woctezuma.github.io", "http://localhost:5000"]
        }
    },
)

limiter = Limiter(
    key_func=get_remote_address,
    app=app,
    default_limits=["25 per hour", "5 per minute"]
)

from app import routes
