import telebot
import subprocess
import os
import json
import time
import threading
from datetime import datetime
from telebot import types
import shutil
import sys
import re

BOT_TOKEN = "8594085700:AAEhfkBEmaMt0SMIirxolr_XOuSVqfaiVAk"
ADMIN_CHAT_ID = 8033743774

bot = telebot.TeleBot(BOT_TOKEN, parse_mode='HTML')

DATA_DIR = "hosting_data"
USERS_DIR = os.path.join(DATA_DIR, "users")
BACKUPS_DIR = os.path.join(DATA_DIR, "backups")
LOGS_DIR = os.path.join(DATA_DIR, "logs")
REQUIREMENTS_DIR = os.path.join(DATA_DIR, "requirements")
TEMP_DIR = os.path.join(DATA_DIR, "temp")

for directory in [DATA_DIR, USERS_DIR, BACKUPS_DIR, LOGS_DIR, REQUIREMENTS_DIR, TEMP_DIR]:
    os.makedirs(directory, exist_ok=True)

STATE_FILE = os.path.join(DATA_DIR, "state.json")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
BROADCAST_FILE = os.path.join(DATA_DIR, "broadcast.json")

running_processes = {}
process_lock = threading.Lock()
user_sessions = {}

DEFAULT_SETTINGS = {
    "free_mode": True,
    "max_restart_attempts": 3,
    "log_rotation_size": 10000,
    "auto_restart": True,
    "backup_interval": 3600,
    "allow_pip_install": True,
    "max_install_time": 300,
    "max_concurrent_scripts": 10,  # Increased from 5 to 10
    "max_file_size": 52428800,  # Increased to 50MB
    "allowed_packages": [
        "requests", "aiohttp", "httpx", "urllib3", "websocket-client", "websockets",
        "flask", "django", "fastapi", "bottle", "cherrypy", "tornado", "sanic",
        "quart", "uvicorn", "gunicorn", "waitress", "werkzeug", "click", "starlette",
        "pydantic", "marshmallow", "twilio", "sendgrid", "boto3", "awscli",
        "google-api-python-client", "firebase-admin", "tweepy", "facebook-sdk",
        "discord.py", "slack-sdk", "telethon", "pyrogram", "tgcrypto", "python-telegram-bot",
        "pyTelegramBotAPI", "sqlalchemy", "psycopg2", "pymysql", "mysql-connector-python",
        "redis", "pymongo", "motor", "cassandra-driver", "influxdb", "neo4j",
        "sqlite3", "dataset", "peewee", "pony", "tortoise-orm",
        "numpy", "pandas", "scipy", "scikit-learn", "opencv-python", "pillow",
        "matplotlib", "seaborn", "plotly", "bokeh", "altair", "dash", "streamlit",
        "tensorflow", "keras", "torch", "torchvision", "torchaudio", "transformers", 
        "datasets", "huggingface-hub", "openai", "langchain", "llama-index", 
        "sentence-transformers", "spacy", "nltk", "gensim", "textblob", "vaderSentiment",
        "beautifulsoup4", "lxml", "html5lib", "selenium", "playwright", "scrapy",
        "pyautogui", "psutil", "pycryptodome", "cryptography", "bcrypt", "passlib",
        "pyjwt", "oauthlib", "requests-oauthlib", "pygame", "pyaudio", "wave",
        "gtts", "pyttsx3", "speechrecognition", "moviepy", "ffmpeg-python", "yt-dlp",
        "pytube", "geopy", "folium", "pytz", "python-dateutil", "openpyxl",
        "pyyaml", "toml", "python-dotenv", "pytest", "unittest", "faker",
        "yfinance", "ccxt", "qrcode", "pyzbar", "pytesseract", "easyocr",
        "docker", "celery", "apscheduler", "schedule", "jinja2", "markdown",
        "reportlab", "python-docx", "python-pptx", "googletrans", "deep-translator",
        "elasticsearch", "whoosh", "faiss", "annoy", "pygal", "missingno",
        "pandas-profiling", "sweetviz", "autoviz", "dtale", "xarray", "dask",
        "librosa", "pydub", "panda3d", "pyopengl", "pyqt5", "pyside2", "kivy",
        "paramiko", "fabric", "scapy", "dnspython", "asyncio", "aiofiles",
        "tqdm", "rich", "colorama", "emoji", "python-slugify", "smtplib", "yagmail",
        "premailer", "sympy", "mpmath", "statistics", "arrow", "pendulum",
        "pint", "astropy", "rdkit", "biopython", "tabulate", "prettytable",
        "asciichartpy", "python-barcode", "face-recognition", "deepface",
        "scikit-image", "imageio", "pyscreenshot", "keyboard", "mouse", "pynput",
        "pyperclip", "screeninfo", "pywinauto", "wxpython", "arcade", "pyglet",
        "soundfile", "audioread", "mutagen", "pocketsphinx", "vosk", "assemblyai",
        "audiotsm", "pyloudnorm", "youtube-search-python", "instagram-scraper",
        "tiktok-scraper", "pinterest-scraper", "pyav", "haversine", "timezonefinder",
        "geopandas", "shapely", "pyproj", "googlemaps", "mapbox", "geocoder",
        "reverse-geocoder", "py-cpuinfo", "gputil", "async-timeout", "termcolor",
        "pyfiglet", "art", "unidecode", "ftfy", "redmail", "emails", "markdown2",
        "commonmark", "mistune", "pandas-datareader", "alpha-vantage", "quandl",
        "binance", "alpaca-trade-api", "backtrader", "zipline", "pyportfolioopt",
        "ffn", "empyrical", "quantstats", "coverage", "pytest-cov", "pytest-xdist",
        "pytest-asyncio", "pytest-timeout", "hypothesis", "factory-boy", "time-machine",
        "pytest-mock", "python-on-whales", "kubernetes", "ansible", "invoke", "doit",
        "luigi", "airflow", "prefect", "dagster", "rq", "dramatiq", "huey",
        "sphinx", "mkdocs", "pdoc", "portray", "mkdocstrings", "weasyprint",
        "pdfkit", "pyfpdf", "xlwings", "translate", "polyglot", "langdetect",
        "fasttext", "pysolr", "haystack", "jina", "marqo", "rank-bm25", "hnswlib",
        "leather", "pivottablejs", "qgrid", "ipysheet", "webargs", "cerberus",
        "wtforms", "flask-wtf", "django-rest-framework", "flask-restful", "connexion",
        "itsdangerous", "argon2-cffi", "pynacl", "rsa", "pip", "setuptools", "wheel",
        "twine", "flit", "poetry", "pipenv", "zarr", "netcdf4", "blaze", "odo",
        "madmom", "essentia", "eyeD3", "tinytag", "music21", "ursina", "moderngl",
        "vispy", "glfw", "sdl2", "cocos2d", "renpy", "aiodns", "trio", "curio",
        "anyio", "gevent", "eventlet", "greenlet", "quantities", "sunpy", "plasmapy",
        "poliastro", "skyfield", "ephem", "pyephem", "astroquery", "lightkurve",
        "openbabel", "pymol", "mdanalysis", "prody", "biopandas", "deepchem",
        "mordred", "cclib", "texttable", "terminaltables", "opencv-python-headless",
        "scikit-learn-extra", "imbalanced-learn", "lightgbm", "xgboost", "catboost",
        "statsmodels", "prophet", "pmdarima", "arch", "pyflux", "tsfresh", "cesium",
        "seaborn", "plotly-express", "bokeh", "holoviews", "datashader", "altair",
        "ggplot", "plotnine", "dash-bootstrap-components", "dash-core-components",
        "dash-html-components", "dash-table", "streamlit-aggrid", "streamlit-echarts",
        "jupyter", "ipython", "ipykernel", "jupyterlab", "notebook", "voila",
        "nbconvert", "nbformat", "papermill", "jupytext", "jupyter-server",
        "jupyter-client", "jupyter-core", "qtconsole", "widgetsnbextension",
        "ipywidgets", "ipympl", "ipyvolume", "ipyleaflet", "bqplot", "ipysheet",
        "ipytree", "ipycanvas", "ipygis", "ipython-genutils", "traitlets",
        "jedi", "parso", "pexpect", "ptyprocess", "pickleshare", "backcall",
        "wcwidth", "prompt-toolkit", "pygments", "stack-data", "pure-eval",
        "asttokens", "executing", "debugpy", "jupyter-console", "jupyter-events",
        "jupyter-server-terminal", "jupyterlab-pygments", "jupyterlab-server",
        "jupyterlab-widgets", "notebook-shim", "jupyter-collaboration",
        "jupyter-lsp", "jupyter-resource-usage", "jupyter-scheduler",
        "jupyterlab-git", "nbdime", "jupyterlab-lsp", "python-lsp-server",
        "jupyter-kite", "jupyterlab-code-formatter", "jupyter-contrib-core",
        "jupyter-nbextensions-configurator", "jupyterthemes", "jupyter-dash",
        "jupyter-bokeh", "jupyter-matplotlib", "jupyter-plotly-dash",
        "jupyterlab-plotly", "jupyterlab-chart-editor", "jupyterlab-geojson",
        "jupyterlab-map-gl", "jupyter-leaflet", "jupyterlab-tutorial",
        "jupyterlab-spreadsheet", "jupyterlab-python-file", "jupyterlab-mathjax3",
        "jupyterlab-latex", "jupyterlab-markup", "jupyterlab-mermaid",
        "jupyterlab-drawio", "jupyterlab-blockly", "jupyterlab-vega2",
        "jupyterlab-vega3", "jupyterlab-vega4", "jupyterlab-vega5",
        "jupyterlab-bqplot", "jupyterlab-ipywidgets", "jupyterlab-toc",
        "jupyterlab-code-snippets", "jupyterlab-github", "jupyterlab-google-drive",
        "jupyterlab-hdf5", "jupyterlab-kernelspy", "jupyterlab-log-console",
        "jupyterlab-notifications", "jupyterlab-shortcutui", "jupyterlab-tour",
        "jupyterlab-translate", "jupyterlab-widgets", "jupyterlab-zen-mode",
        "jupyterlab-theme-toggle", "jupyterlab-topbar", "jupyterlab-statusbar",
        "jupyterlab-completer", "jupyterlab-debugger", "jupyterlab-inspector",
        "jupyterlab-property-inspector", "jupyterlab-settingregistry",
        "jupyterlab-statedb", "jupyterlab-ui-components", "jupyterlab-apputils",
        "jupyterlab-docmanager", "jupyterlab-docprovider", "jupyterlab-docregistry",
        "jupyterlab-documentsearch", "jupyterlab-filebrowser", "jupyterlab-fileeditor",
        "jupyterlab-launcher", "jupyterlab-mainmenu", "jupyterlab-notebook",
        "jupyterlab-outputarea", "jupyterlab-rendermime", "jupyterlab-services",
        "jupyterlab-terminal", "jupyterlab-tooltip", "jupyterlab-vdom",
        "jupyterlab-vega2-extension", "jupyterlab-vega3-extension",
        "jupyterlab-vega4-extension", "jupyterlab-vega5-extension",
        "jupyterlab-bqplot-extension", "jupyterlab-plotly-extension",
        "jupyterlab-chart-editor-extension", "jupyterlab-geojson-extension",
        "jupyterlab-map-gl-extension", "jupyter-leaflet-extension",
        "jupyterlab-tutorial-extension", "jupyterlab-spreadsheet-extension",
        "jupyterlab-python-file-extension", "jupyterlab-mathjax3-extension",
        "jupyterlab-latex-extension", "jupyterlab-markup-extension",
        "jupyterlab-mermaid-extension", "jupyterlab-drawio-extension",
        "jupyterlab-blockly-extension", "jupyterlab-zen-mode-extension",
        "jupyterlab-theme-toggle-extension", "jupyterlab-topbar-extension",
        "jupyterlab-statusbar-extension", "jupyterlab-completer-extension",
        "jupyterlab-debugger-extension", "jupyterlab-inspector-extension",
        "jupyterlab-property-inspector-extension", "jupyterlab-settingregistry-extension",
        "jupyterlab-statedb-extension", "jupyterlab-ui-components-extension",
        "jupyterlab-apputils-extension", "jupyterlab-docmanager-extension",
        "jupyterlab-docprovider-extension", "jupyterlab-docregistry-extension",
        "jupyterlab-documentsearch-extension", "jupyterlab-filebrowser-extension",
        "jupyterlab-fileeditor-extension", "jupyterlab-launcher-extension",
        "jupyterlab-mainmenu-extension", "jupyterlab-notebook-extension",
        "jupyterlab-outputarea-extension", "jupyterlab-rendermime-extension",
        "jupyterlab-services-extension", "jupyterlab-terminal-extension",
        "jupyterlab-tooltip-extension", "jupyterlab-vdom-extension"
    ]
}

def load_system_data():
    global settings, state, broadcast_queue
    
    try:
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                loaded_settings = json.load(f)
                settings = DEFAULT_SETTINGS.copy()
                settings.update(loaded_settings)
        else:
            settings = DEFAULT_SETTINGS.copy()
        
        if os.path.exists(STATE_FILE):
            with open(STATE_FILE, 'r', encoding='utf-8') as f:
                state = json.load(f)
                if "admins" not in state:
                    state["admins"] = [ADMIN_CHAT_ID]
                if "premium_users" not in state:
                    state["premium_users"] = []
                if "user_files" not in state:
                    state["user_files"] = {}
                if "running_scripts" not in state:
                    state["running_scripts"] = {}
                if "user_stats" not in state:
                    state["user_stats"] = {}
                if "installed_packages" not in state:
                    state["installed_packages"] = {}
                if "system_stats" not in state:
                    state["system_stats"] = {
                        "total_uploads": 0,
                        "total_executions": 0,
                        "bot_start_time": time.time(),
                        "total_errors": 0
                    }
        else:
            state = {
                "admins": [ADMIN_CHAT_ID],
                "premium_users": [],
                "user_files": {},
                "running_scripts": {},
                "user_stats": {},
                "installed_packages": {},
                "system_stats": {
                    "total_uploads": 0,
                    "total_executions": 0,
                    "bot_start_time": time.time(),
                    "total_errors": 0
                }
            }
        
        if os.path.exists(BROADCAST_FILE):
            with open(BROADCAST_FILE, 'r', encoding='utf-8') as f:
                broadcast_queue = json.load(f)
        else:
            broadcast_queue = {"pending": [], "sent": []}
        
        save_system_data()
        
    except Exception as e:
        print(f"Error loading system data: {e}")
        settings = DEFAULT_SETTINGS.copy()
        state = {
            "admins": [ADMIN_CHAT_ID],
            "premium_users": [],
            "user_files": {},
            "running_scripts": {},
            "user_stats": {},
            "installed_packages": {},
            "system_stats": {
                "total_uploads": 0,
                "total_executions": 0,
                "bot_start_time": time.time(),
                "total_errors": 0
            }
        }
        broadcast_queue = {"pending": [], "sent": []}
        save_system_data()

def save_system_data():
    try:
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(settings, f, indent=2, ensure_ascii=False)
        
        with open(STATE_FILE, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
            
        with open(BROADCAST_FILE, 'w', encoding='utf-8') as f:
            json.dump(broadcast_queue, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Error saving system data: {e}")

load_system_data()

def is_admin(user_id):
    return user_id in state["admins"]

def extract_imports_from_code(code):
    stdlib_modules = {
        'os', 'sys', 'time', 'datetime', 'json', 're', 'math', 'random', 
        'threading', 'subprocess', 'logging', 'pathlib', 'shutil', 'glob',
        'collections', 'itertools', 'functools', 'hashlib', 'base64',
        'urllib', 'ssl', 'socket', 'email', 'csv', 'xml', 'zipfile',
        'tempfile', 'stat', 'errno', 'getopt', 'argparse', 'configparser',
        'asyncio', 'queue', 'struct', 'binascii', 'hmac', 'secrets',
        'uuid', 'calendar', 'weakref', 'copy', 'pprint', 'traceback',
        'abc', 'atexit', 'bisect', 'codecs', 'contextlib', 'copyreg',
        'dataclasses', 'decimal', 'enum', 'fractions', 'gc', 'inspect',
        'io', 'keyword', 'marshal', 'mmap', 'operator', 'platform',
        'posix', 'signal', 'sqlite3', 'string', 'textwrap', 'types', 'typing',
        'unicodedata', 'warnings'
    }
    
    required_packages = set()
    
    patterns = [
        r'^\s*import\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\s*,\s*[a-zA-Z_][a-zA-Z0-9_]*)*)',
        r'^\s*from\s+([a-zA-Z_][a-zA-Z0-9_]*(\.[a-zA-Z_][a-zA-Z0-9_]*)*)\s+import',
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, code, re.MULTILINE)
        for match in matches:
            if isinstance(match, tuple):
                modules = match[0].split(',')
                for module in modules:
                    module = module.strip().split('.')[0]
                    if module and module not in stdlib_modules:
                        required_packages.add(module)
            else:
                module = match.split('.')[0]
                if module and module not in stdlib_modules:
                    required_packages.add(module)
    
    package_mapping = {
        'telebot': 'pyTelegramBotAPI', 'PIL': 'Pillow', 'bs4': 'beautifulsoup4',
        'sklearn': 'scikit-learn', 'cv2': 'opencv-python', 'yaml': 'PyYAML',
        'discord': 'discord.py', 'twitter': 'tweepy', 'slack': 'slack-sdk',
        'telegram': 'python-telegram-bot', 'mysql': 'mysql-connector-python',
        'sqlalchemy': 'SQLAlchemy', 'flask': 'Flask', 'fastapi': 'fastapi',
        'aiohttp': 'aiohttp', 'requests': 'requests', 'selenium': 'selenium',
        'pandas': 'pandas', 'numpy': 'numpy', 'scipy': 'scipy', 'matplotlib': 'matplotlib',
        'tensorflow': 'tensorflow', 'torch': 'torch', 'keras': 'keras', 'spacy': 'spacy',
        'opencv': 'opencv-python', 'pillow': 'Pillow', 'moviepy': 'moviepy',
        'yt_dlp': 'yt-dlp', 'gtts': 'gTTS', 'speech_recognition': 'SpeechRecognition',
        'pyttsx3': 'pyttsx3', 'pyaudio': 'pyaudio', 'pygame': 'pygame', 'pyautogui': 'pyautogui',
        'psutil': 'psutil', 'pycryptodome': 'pycryptodome', 'cryptography': 'cryptography',
        'twilio': 'twilio', 'boto3': 'boto3', 'docker': 'docker', 'celery': 'celery',
        'pytest': 'pytest', 'faker': 'faker', 'yfinance': 'yfinance', 'ccxt': 'ccxt',
        'qrcode': 'qrcode', 'pyzbar': 'pyzbar', 'pytesseract': 'pytesseract', 'geopy': 'geopy',
        'folium': 'folium', 'pytz': 'pytz', 'dateutil': 'python-dateutil', 'openpyxl': 'openpyxl',
        'pyyaml': 'PyYAML', 'toml': 'toml', 'dotenv': 'python-dotenv', 'jwt': 'PyJWT',
        'bcrypt': 'bcrypt', 'pip': 'pip', 'setuptools': 'setuptools',
        'librosa': 'librosa', 'pydub': 'pydub', 'telegram.ext': 'python-telegram-bot'
    }
    
    mapped_packages = set()
    for pkg in required_packages:
        mapped_pkg = package_mapping.get(pkg, pkg)
        if mapped_pkg:
            mapped_packages.add(mapped_pkg)
    
    return list(mapped_packages)

def check_package_requirements(user_id, filename):
    user_dir = get_user_dir(user_id)
    file_path = os.path.join(user_dir, filename)
    
    if not os.path.exists(file_path):
        return {"success": False, "message": "File not found"}
    
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            code = f.read()
        
        required_packages = extract_imports_from_code(code)
        
        if not required_packages:
            return {"success": True, "message": "No external packages required", "packages": []}
        
        installed_packages = state["installed_packages"].get(str(user_id), [])
        already_installed = []
        need_installation = []
        
        for pkg in required_packages:
            if pkg in installed_packages:
                already_installed.append(pkg)
            else:
                need_installation.append(pkg)
        
        allowed_packages = []
        disallowed_packages = []
        
        for pkg in need_installation:
            if pkg in settings["allowed_packages"]:
                allowed_packages.append(pkg)
            else:
                disallowed_packages.append(pkg)
        
        if disallowed_packages:
            return {
                "success": False,
                "message": "Some packages are not allowed",
                "allowed_packages": allowed_packages,
                "disallowed_packages": disallowed_packages,
                "already_installed": already_installed
            }
        
        return {
            "success": True,
            "message": f"Found {len(required_packages)} required packages",
            "packages": need_installation,
            "already_installed": already_installed
        }
        
    except Exception as e:
        return {"success": False, "message": f"Error checking packages: {str(e)}"}

def install_packages_for_user(user_id, packages):
    if not packages:
        return {"success": True, "message": "No packages to install"}
    
    if not settings.get("allow_pip_install", True):
        return {"success": False, "message": "Package installation is disabled"}
    
    try:
        user_req_dir = os.path.join(REQUIREMENTS_DIR, str(user_id))
        os.makedirs(user_req_dir, exist_ok=True)
        
        requirements_file = os.path.join(user_req_dir, f"requirements_{int(time.time())}.txt")
        with open(requirements_file, 'w') as f:
            for pkg in packages:
                f.write(f"{pkg}\n")
        
        # Platform-specific pip commands
        if 'com.termux' in os.environ.get('PREFIX', '') or hasattr(sys, 'getandroidapilevel'):
            # Termux/PyDroid
            pip_cmd = [sys.executable, "-m", "pip", "install", "--no-cache-dir"]
        else:
            # Regular Linux/Windows
            pip_cmd = [sys.executable, "-m", "pip", "install", "--user", "--no-cache-dir"]
        
        # Add timeout and better error handling
        process = subprocess.Popen(
            pip_cmd + ["-r", requirements_file],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            universal_newlines=True
        )
        
        try:
            stdout, stderr = process.communicate(timeout=settings.get("max_install_time", 300))
            success = process.returncode == 0
            
            try:
                os.remove(requirements_file)
            except:
                pass
            
            if success:
                if str(user_id) not in state["installed_packages"]:
                    state["installed_packages"][str(user_id)] = []
                
                for pkg in packages:
                    if pkg not in state["installed_packages"][str(user_id)]:
                        state["installed_packages"][str(user_id)].append(pkg)
                
                save_system_data()
                return {
                    "success": True, 
                    "message": f"✅ Installed {len(packages)} packages successfully!",
                    "details": stdout[-500:] if stdout else "No output"
                }
            else:
                error_msg = stderr if stderr else stdout
                return {
                    "success": False, 
                    "message": f"❌ Installation failed",
                    "details": error_msg[-1000:] if error_msg else "Unknown error"
                }
                
        except subprocess.TimeoutExpired:
            process.kill()
            return {"success": False, "message": "⏰ Installation timed out"}
            
    except Exception as e:
        return {"success": False, "message": f"🚨 Installation error: {str(e)}"}

def get_user_dir(user_id):
    user_dir = os.path.join(USERS_DIR, str(user_id))
    os.makedirs(user_dir, exist_ok=True)
    return user_dir

def get_user_files(user_id):
    user_dir = get_user_dir(user_id)
    try:
        files = [f for f in os.listdir(user_dir) if f.endswith('.py')]
        state["user_files"][str(user_id)] = files
        save_system_data()
        return files
    except Exception as e:
        print(f"Error getting user files: {e}")
        return []

def get_user_log_file(user_id, filename):
    user_dir = get_user_dir(user_id)
    base_name = os.path.splitext(filename)[0]
    return os.path.join(user_dir, f"{base_name}.log")

def is_premium(user_id):
    return user_id in state["premium_users"]

def can_run_scripts(user_id):
    if is_admin(user_id) or is_premium(user_id):
        return True
    return settings.get("free_mode", True)

def get_user_stats(user_id):
    user_id_str = str(user_id)
    if user_id_str not in state["user_stats"]:
        state["user_stats"][user_id_str] = {
            "uploads": 0,
            "executions": 0,
            "last_activity": time.time(),
            "files": [],
            "total_runtime": 0,
            "errors": 0
        }
        save_system_data()
    return state["user_stats"][user_id_str]

def update_user_activity(user_id):
    stats = get_user_stats(user_id)
    stats["last_activity"] = time.time()
    save_system_data()

def get_user_running_scripts(user_id):
    count = 0
    with process_lock:
        for key in running_processes:
            if key.startswith(f"{user_id}_"):
                count += 1
    return count

def can_user_run_more_scripts(user_id):
    if is_admin(user_id):
        return True
    max_scripts = settings.get("max_concurrent_scripts", 10)
    return get_user_running_scripts(user_id) < max_scripts

def log_script_output(process, user_id, filename):
    log_file = get_user_log_file(user_id, filename)
    start_time = time.time()
    
    try:
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"\n{'='*50}\n")
            f.write(f"Script: {filename}\n")
            f.write(f"User: {user_id}\n")
            f.write(f"Start: {datetime.now()}\n")
            f.write(f"{'='*50}\n\n")
        
        while True:
            if process.poll() is not None:
                break
            try:
                output = process.stdout.readline()
                if output:
                    with open(log_file, 'a', encoding='utf-8') as f:
                        f.write(output)
                time.sleep(0.1)
            except:
                break
        
        end_time = time.time()
        runtime = end_time - start_time
        
        user_stats = get_user_stats(user_id)
        user_stats["total_runtime"] += runtime
        
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"\n{'='*50}\n")
            f.write(f"Exit Code: {process.returncode}\n")
            f.write(f"Runtime: {runtime:.2f} seconds\n")
            f.write(f"End: {datetime.now()}\n")
            f.write(f"{'='*50}\n")
            
    except Exception as e:
        print(f"Log error: {e}")

def get_log_tail(user_id, filename, lines=50):
    log_file = get_user_log_file(user_id, filename)
    if not os.path.exists(log_file):
        return "No log file found"
    
    try:
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.readlines()
            if not content:
                return "Log file is empty"
            
            log_content = ''.join(content[-lines:])
            
            if "Script started" in log_content and len(log_content) < 100:
                return "Script is running... (No output yet)"
            
            return log_content
    except Exception as e:
        return f"Error reading log: {str(e)}"

def format_uptime(seconds):
    days, seconds = divmod(seconds, 86400)
    hours, seconds = divmod(seconds, 3600)
    minutes, seconds = divmod(seconds, 60)
    
    if days > 0:
        return f"{int(days)}d {int(hours)}h {int(minutes)}m"
    elif hours > 0:
        return f"{int(hours)}h {int(minutes)}m"
    else:
        return f"{int(minutes)}m"

def get_system_stats():
    try:
        total, used, free = shutil.disk_usage("/")
        disk_used_gb = used // (1024 ** 3)
        disk_total_gb = total // (1024 ** 3)
        disk_percent = (used / total) * 100
        
        return {
            "disk_used": disk_used_gb,
            "disk_total": disk_total_gb,
            "disk_percent": round(disk_percent, 1)
        }
    except:
        return {
            "disk_used": 0,
            "disk_total": 0,
            "disk_percent": 0
        }

def escape_html(text):
    """Escape HTML special characters"""
    if not text:
        return ""
    return str(text).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;').replace("'", '&#x27;')

@bot.message_handler(commands=['start'])
def start_command(message):
    try:
        user_id = message.from_user.id
        update_user_activity(user_id)
        
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        buttons = [
            types.InlineKeyboardButton("📤 Upload File", callback_data="upload_file"),
            types.InlineKeyboardButton("📂 My Files", callback_data="my_files"),
            types.InlineKeyboardButton("📋 Logs", callback_data="view_logs"),
            types.InlineKeyboardButton("❓ Help", callback_data="help"),
            types.InlineKeyboardButton("📦 Packages", callback_data="view_packages"),
            types.InlineKeyboardButton("📊 Status", callback_data="view_status")
        ]
        
        if is_admin(user_id):
            admin_btn = types.InlineKeyboardButton("⚙️ Admin", callback_data="admin_panel")
            buttons.append(admin_btn)
        
        keyboard.add(buttons[0], buttons[1])
        keyboard.add(buttons[2], buttons[3])
        keyboard.add(buttons[4], buttons[5])
        
        if is_admin(user_id):
            keyboard.add(buttons[6])
    
        user_stats = get_user_stats(user_id)
        user_files = get_user_files(user_id)
        
        status = "🟢 ON" if settings.get("free_mode", True) else "🔴 OFF"
        user_type = "👑 Admin" if is_admin(user_id) else "💎 Premium" if is_premium(user_id) else "👤 User"
        running_count = get_user_running_scripts(user_id)
        max_scripts = settings.get("max_concurrent_scripts", 10)
        
        welcome_text = f"""
<b>🤖 Welcome to Kirapy Hosting Bot</b>
<i>Powered by @harukipy</i>

<b>Features:</b>
• 24/7 Python file hosting
• Auto-restart on crashes  
• Real-time logs
• Multi-file support
• {len(settings['allowed_packages'])}+ Package support
• Auto dependency installation

<b>Your Stats:</b>
• Files: {len(user_files)}
• Executions: {user_stats['executions']}
• Running: {running_count}/{max_scripts}
• Account: {user_type}

<b>System Status:</b>
• Free Mode: {status}
• Total Uploads: {state['system_stats']['total_uploads']}
• Uptime: {format_uptime(time.time() - state['system_stats']['bot_start_time'])}
        """
        
        bot.send_message(message.chat.id, welcome_text, reply_markup=keyboard)
    except Exception as e:
        print(f"Error in start command: {e}")
        bot.send_message(message.chat.id, "Error loading bot. Please try again.")

@bot.message_handler(commands=['help'])
def help_command(message):
    try:
        user_id = message.from_user.id
        is_adm = is_admin(user_id)
        
        help_text = """
<b>Bot Commands:</b>

<b>File Management:</b>
/start - Main menu
/myfiles - List your files  
/upload - Upload Python file

<b>Script Control:</b>
/run filename - Run script
/stop filename - Stop script  
/restart filename - Restart script
/logs filename - View script logs

<b>System Info:</b>
/status - Your account status
/packages - Installed packages
"""
        
        if is_adm:
            help_text += """
<b>Admin Commands:</b>
/system - System statistics
/togglefreemode - Toggle free mode
/addpremium user_id - Add premium user
/removepremium user_id - Remove premium user
/broadcast - Send message to all users
/cleanlogs - Clean system logs
/togglepip - Toggle package installation
/stopall - Stop all running scripts
/addadmin user_id - Add admin user
"""
        
        bot.send_message(message.chat.id, help_text)
    except Exception as e:
        print(f"Error in help command: {e}")

@bot.message_handler(commands=['myfiles'])
def myfiles_command(message):
    try:
        user_id = message.from_user.id
        update_user_activity(user_id)
        
        user_files = get_user_files(user_id)
        
        if not user_files:
            bot.send_message(message.chat.id, "You don't have any uploaded files. Use Upload File to add files.")
            return
        
        keyboard = types.InlineKeyboardMarkup()
        for file in user_files:
            btn = types.InlineKeyboardButton(f"📄 {file}", callback_data=f"manage_{file}")
            keyboard.add(btn)
        
        back_btn = types.InlineKeyboardButton("🔙 Back", callback_data="main_menu")
        keyboard.add(back_btn)
        
        bot.send_message(message.chat.id, f"<b>Your Files ({len(user_files)}):</b>", reply_markup=keyboard)
    except Exception as e:
        print(f"Error in myfiles command: {e}")
        bot.send_message(message.chat.id, "Error loading files. Please try again.")

@bot.message_handler(commands=['logs'])
def logs_command(message):
    try:
        user_id = message.from_user.id
        update_user_activity(user_id)
        
        user_files = get_user_files(user_id)
        
        if not user_files:
            bot.send_message(message.chat.id, "No files available for log viewing.")
            return
        
        keyboard = types.InlineKeyboardMarkup()
        for file in user_files:
            btn = types.InlineKeyboardButton(f"📄 {file}", callback_data=f"logs_{file}")
            keyboard.add(btn)
        
        back_btn = types.InlineKeyboardButton("🔙 Back", callback_data="main_menu")
        keyboard.add(back_btn)
        
        bot.send_message(message.chat.id, "<b>Select file to view logs:</b>", reply_markup=keyboard)
    except Exception as e:
        print(f"Error in logs command: {e}")

@bot.message_handler(commands=['status'])
def status_command(message):
    try:
        user_id = message.from_user.id
        update_user_activity(user_id)
        
        user_stats = get_user_stats(user_id)
        user_files = get_user_files(user_id)
        running_count = get_user_running_scripts(user_id)
        max_scripts = settings.get("max_concurrent_scripts", 10)
        
        status_text = f"""
<b>Account Status</b>

<b>User Info:</b>
• User ID: <code>{user_id}</code>
• Account Type: {'👑 Admin' if is_admin(user_id) else '💎 Premium' if is_premium(user_id) else '👤 User'}
• Last Activity: {datetime.fromtimestamp(user_stats['last_activity']).strftime('%Y-%m-%d %H:%M')}

<b>File Statistics:</b>
• Total Files: {len(user_files)}
• Files Uploaded: {user_stats['uploads']}
• Scripts Executed: {user_stats['executions']}
• Running Scripts: {running_count}/{max_scripts}
• Total Runtime: {user_stats.get('total_runtime', 0):.1f} seconds
• Errors: {user_stats.get('errors', 0)}

<b>System Status:</b>
• Free Mode: {'🟢 ON' if settings.get('free_mode', True) else '🔴 OFF'}
• Package Installation: {'🟢 ON' if settings.get('allow_pip_install', True) else '🔴 OFF'}
• Auto Restart: {'🟢 ON' if settings.get('auto_restart', True) else '🔴 OFF'}
        """
        
        bot.send_message(message.chat.id, status_text)
    except Exception as e:
        print(f"Error in status command: {e}")

@bot.message_handler(commands=['packages'])
def packages_command(message):
    try:
        user_id = message.from_user.id
        update_user_activity(user_id)
        
        installed_packages = state["installed_packages"].get(str(user_id), [])
        
        if not installed_packages:
            bot.send_message(message.chat.id, "You don't have any installed packages.")
            return
        
        packages_text = "<b>Your Installed Packages:</b>\n\n"
        for i, pkg in enumerate(installed_packages, 1):
            packages_text += f"{i}. <code>{escape_html(pkg)}</code>\n"
        
        bot.send_message(message.chat.id, packages_text)
    except Exception as e:
        print(f"Error in packages command: {e}")

@bot.message_handler(commands=['system'])
def system_command(message):
    try:
        user_id = message.from_user.id
        if not is_admin(user_id):
            bot.send_message(message.chat.id, "Admin access required.")
            return
        
        total_files = 0
        for uid in state["user_stats"]:
            try:
                total_files += len(get_user_files(int(uid)))
            except:
                pass
                
        total_users = len(state["user_stats"])
        active_users = len([uid for uid, stats in state["user_stats"].items() 
                           if time.time() - stats["last_activity"] < 86400])
        
        system_stats = get_system_stats()
        
        total_installed_packages = sum(len(pkgs) for pkgs in state["installed_packages"].values())
        unique_packages = set()
        for pkgs in state["installed_packages"].values():
            unique_packages.update(pkgs)
        
        system_text = f"""
<b>System Statistics</b>

<b>Users:</b>
• Total Users: {total_users}
• Active Users (24h): {active_users}
• Admins: {len(state['admins'])}
• Premium Users: {len(state['premium_users'])}

<b>Performance:</b>
• Total Uploads: {state['system_stats']['total_uploads']}
• Total Executions: {state['system_stats']['total_executions']}
• Running Scripts: {len(running_processes)}
• Total Files: {total_files}
• Total Errors: {state['system_stats']['total_errors']}

<b>Packages:</b>
• Installed Packages: {total_installed_packages}
• Unique Packages: {len(unique_packages)}
• Allowed Packages: {len(settings['allowed_packages'])}

<b>Settings:</b>
• Free Mode: {'🟢 ON' if settings.get('free_mode', True) else '🔴 OFF'}
• Max Concurrent: {settings.get('max_concurrent_scripts', 10)}
• Auto Restart: {'🟢 ON' if settings.get('auto_restart', True) else '🔴 OFF'}
• Package Install: {'🟢 ON' if settings.get('allow_pip_install', True) else '🔴 OFF'}
• Max File Size: {settings.get('max_file_size', 52428800) // 1024 // 1024}MB

<b>Resources:</b>
• Disk Usage: {system_stats['disk_percent']}% ({system_stats['disk_used']}GB / {system_stats['disk_total']}GB)

<b>Uptime:</b> {format_uptime(time.time() - state['system_stats']['bot_start_time'])}
        """
        
        bot.send_message(message.chat.id, system_text)
    except Exception as e:
        print(f"Error in system command: {e}")

@bot.message_handler(commands=['togglefreemode'])
def toggle_free_mode(message):
    try:
        user_id = message.from_user.id
        if not is_admin(user_id):
            bot.send_message(message.chat.id, "Admin access required.")
            return
        
        settings["free_mode"] = not settings.get("free_mode", True)
        save_system_data()
        
        status = "ENABLED" if settings["free_mode"] else "DISABLED"
        bot.send_message(message.chat.id, f"Free mode has been {status}")
    except Exception as e:
        print(f"Error in togglefreemode: {e}")

@bot.message_handler(commands=['addpremium'])
def addpremium_command(message):
    try:
        user_id = message.from_user.id
        if not is_admin(user_id):
            bot.send_message(message.chat.id, "Admin access required.")
            return
        
        parts = message.text.split()
        if len(parts) != 2:
            bot.send_message(message.chat.id, "Usage: /addpremium user_id")
            return
            
        try:
            premium_id = int(parts[1])
            if premium_id not in state["premium_users"]:
                state["premium_users"].append(premium_id)
                save_system_data()
                bot.send_message(message.chat.id, f"User {premium_id} added as premium.")
            else:
                bot.send_message(message.chat.id, "User is already premium.")
        except ValueError:
            bot.send_message(message.chat.id, "Invalid user ID. Please provide a numeric user ID.")
    except Exception as e:
        bot.send_message(message.chat.id, f"Error: {str(e)}")

@bot.message_handler(commands=['removepremium'])
def removepremium_command(message):
    try:
        user_id = message.from_user.id
        if not is_admin(user_id):
            bot.send_message(message.chat.id, "Admin access required.")
            return
        
        parts = message.text.split()
        if len(parts) != 2:
            bot.send_message(message.chat.id, "Usage: /removepremium user_id")
            return
            
        try:
            premium_id = int(parts[1])
            if premium_id in state["premium_users"]:
                state["premium_users"].remove(premium_id)
                save_system_data()
                bot.send_message(message.chat.id, f"User {premium_id} removed from premium.")
            else:
                bot.send_message(message.chat.id, "User is not premium.")
        except ValueError:
            bot.send_message(message.chat.id, "Invalid user ID. Please provide a numeric user ID.")
    except Exception as e:
        bot.send_message(message.chat.id, f"Error: {str(e)}")

@bot.message_handler(commands=['addadmin'])
def addadmin_command(message):
    try:
        user_id = message.from_user.id
        if not is_admin(user_id):
            bot.send_message(message.chat.id, "Admin access required.")
            return
        
        parts = message.text.split()
        if len(parts) != 2:
            bot.send_message(message.chat.id, "Usage: /addadmin user_id")
            return
            
        try:
            admin_id = int(parts[1])
            if admin_id not in state["admins"]:
                state["admins"].append(admin_id)
                save_system_data()
                bot.send_message(message.chat.id, f"User {admin_id} added as admin.")
            else:
                bot.send_message(message.chat.id, "User is already admin.")
        except ValueError:
            bot.send_message(message.chat.id, "Invalid user ID. Please provide a numeric user ID.")
    except Exception as e:
        bot.send_message(message.chat.id, f"Error: {str(e)}")

@bot.message_handler(commands=['cleanlogs'])
def cleanlogs_command(message):
    try:
        user_id = message.from_user.id
        if not is_admin(user_id):
            bot.send_message(message.chat.id, "Admin access required.")
            return
        
        cleaned_count = 0
        for root, dirs, files in os.walk(LOGS_DIR):
            for file in files:
                if file.endswith('.log'):
                    file_path = os.path.join(root, file)
                    try:
                        if os.path.getctime(file_path) < time.time() - 7 * 86400:
                            os.remove(file_path)
                            cleaned_count += 1
                    except:
                        pass
        
        for user_id_str in state["user_stats"]:
            try:
                user_dir = get_user_dir(int(user_id_str))
                for file in os.listdir(user_dir):
                    if file.endswith('.log'):
                        file_path = os.path.join(user_dir, file)
                        try:
                            if os.path.getctime(file_path) < time.time() - 7 * 86400:
                                os.remove(file_path)
                                cleaned_count += 1
                        except:
                            pass
            except:
                pass
        
        bot.send_message(message.chat.id, f"System logs cleaned! Removed {cleaned_count} old log files.")
    except Exception as e:
        bot.send_message(message.chat.id, f"Error cleaning logs: {str(e)}")

@bot.message_handler(commands=['togglepip'])
def togglepip_command(message):
    try:
        user_id = message.from_user.id
        if not is_admin(user_id):
            bot.send_message(message.chat.id, "Admin access required.")
            return
        
        settings["allow_pip_install"] = not settings.get("allow_pip_install", True)
        save_system_data()
        
        status = "ENABLED" if settings["allow_pip_install"] else "DISABLED"
        bot.send_message(message.chat.id, f"Package installation has been {status}")
    except Exception as e:
        print(f"Error in togglepip: {e}")

@bot.message_handler(commands=['stopall'])
def stopall_command(message):
    try:
        user_id = message.from_user.id
        if not is_admin(user_id):
            bot.send_message(message.chat.id, "Admin access required.")
            return
        
        stopped_count = 0
        with process_lock:
            for script_key, process in list(running_processes.items()):
                try:
                    process.terminate()
                    try:
                        process.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        process.kill()
                    stopped_count += 1
                except:
                    pass
            
            running_processes.clear()
        
        bot.send_message(message.chat.id, f"🛑 Stopped all {stopped_count} running scripts!")
    except Exception as e:
        bot.send_message(message.chat.id, f"Error stopping scripts: {str(e)}")

@bot.message_handler(commands=['restart'])
def restart_command(message):
    try:
        user_id = message.from_user.id
        update_user_activity(user_id)
        
        parts = message.text.split()
        if len(parts) != 2:
            bot.send_message(message.chat.id, "Usage: /restart filename")
            return
        
        filename = parts[1]
        restart_user_script(message, user_id, filename)
        
    except Exception as e:
        bot.send_message(message.chat.id, f"Error: {str(e)}")

@bot.message_handler(commands=['stop'])
def stop_command(message):
    try:
        user_id = message.from_user.id
        update_user_activity(user_id)
        
        parts = message.text.split()
        if len(parts) != 2:
            bot.send_message(message.chat.id, "Usage: /stop filename")
            return
        
        filename = parts[1]
        stop_user_script(message, user_id, filename)
        
    except Exception as e:
        bot.send_message(message.chat.id, f"Error: {str(e)}")

@bot.message_handler(commands=['broadcast'])
def broadcast_command(message):
    try:
        user_id = message.from_user.id
        if not is_admin(user_id):
            bot.send_message(message.chat.id, "Admin access required.")
            return
        
        user_sessions[user_id] = {"action": "broadcast", "step": "waiting_message"}
        bot.send_message(message.chat.id, "Please send the broadcast message:")
        
    except Exception as e:
        print(f"Error in broadcast command: {e}")

@bot.message_handler(content_types=['document'])
def handle_file_upload(message):
    try:
        user_id = message.from_user.id
        update_user_activity(user_id)
        
        if not message.document.file_name.endswith('.py'):
            bot.send_message(message.chat.id, "Only Python (.py) files are allowed.")
            return
        
        max_file_size = settings.get("max_file_size", 52428800)
        if message.document.file_size > max_file_size:
            bot.send_message(message.chat.id, f"File too large. Maximum size is {max_file_size // 1024 // 1024}MB.")
            return
        
        file_info = bot.get_file(message.document.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        user_dir = get_user_dir(user_id)
        file_path = os.path.join(user_dir, message.document.file_name)
        
        with open(file_path, 'wb') as f:
            f.write(downloaded_file)
        
        user_stats = get_user_stats(user_id)
        user_stats["uploads"] += 1
        if message.document.file_name not in user_stats["files"]:
            user_stats["files"].append(message.document.file_name)
        state["system_stats"]["total_uploads"] += 1
        
        get_user_files(user_id)
        save_system_data()
        
        package_info = check_package_requirements(user_id, message.document.file_name)
        
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        run_btn = types.InlineKeyboardButton("▶️ Run", callback_data=f"run_{message.document.file_name}")
        manage_btn = types.InlineKeyboardButton("⚙️ Manage", callback_data=f"manage_{message.document.file_name}")
        auto_install_btn = types.InlineKeyboardButton("🚀 Auto Install & Run", callback_data=f"auto_install_{message.document.file_name}")
        
        if package_info["success"] and package_info.get("packages"):
            install_btn = types.InlineKeyboardButton("📦 Install Packages", callback_data=f"install_{message.document.file_name}")
            keyboard.row(run_btn, manage_btn)
            keyboard.row(install_btn, auto_install_btn)
            
            package_message = f"\n\n<b>Package Requirements:</b>\nRequired: {', '.join(package_info['packages'][:8])}{'...' if len(package_info['packages']) > 8 else ''}"
        else:
            keyboard.row(run_btn, manage_btn)
            if package_info.get("already_installed"):
                package_message = f"\n\n<b>All packages already installed:</b> {', '.join(package_info['already_installed'][:8])}{'...' if len(package_info['already_installed']) > 8 else ''}"
            else:
                package_message = f"\n\n<b>No additional packages required</b>"
        
        if not package_info["success"] and "disallowed_packages" in package_info:
            package_message = f"\n\n<b>Restricted Packages:</b>\n{', '.join(package_info['disallowed_packages'])}"
        
        bot.send_message(
            message.chat.id,
            f"<b>✅ File uploaded successfully!</b>\n\n"
            f"File: <code>{escape_html(message.document.file_name)}</code>\n"
            f"Size: {len(downloaded_file)} bytes"
            f"{package_message}\n\n"
            f"<b>Choose an action:</b>",
            reply_markup=keyboard
        )
        
    except Exception as e:
        print(f"Upload error: {e}")
        bot.send_message(message.chat.id, f"Upload error: {str(e)}")

@bot.message_handler(func=lambda message: True, content_types=['text'])
def handle_text_messages(message):
    try:
        user_id = message.from_user.id
        update_user_activity(user_id)
        
        if user_id in user_sessions:
            session = user_sessions[user_id]
            
            if session["action"] == "broadcast" and session["step"] == "waiting_message":
                broadcast_message = message.text
                keyboard = types.InlineKeyboardMarkup()
                confirm_btn = types.InlineKeyboardButton("✅ Confirm", callback_data="broadcast_confirm")
                cancel_btn = types.InlineKeyboardButton("❌ Cancel", callback_data="broadcast_cancel")
                keyboard.row(confirm_btn, cancel_btn)
                
                user_sessions[user_id] = {
                    "action": "broadcast", 
                    "step": "waiting_confirmation",
                    "message": broadcast_message
                }
                
                bot.send_message(
                    message.chat.id,
                    f"<b>Broadcast Preview:</b>\n\n{broadcast_message}\n\n"
                    f"This will be sent to {len(state['user_stats'])} users.\n"
                    f"Confirm broadcast?",
                    reply_markup=keyboard
                )
                return
        
        # Handle direct commands without slash
        text = message.text.strip()
        if text.startswith('run ') and len(text.split()) >= 2:
            filename = text.split(' ', 1)[1]
            run_user_script(message, user_id, filename)
        elif text.startswith('stop ') and len(text.split()) >= 2:
            filename = text.split(' ', 1)[1]
            stop_user_script(message, user_id, filename)
        elif text.startswith('restart ') and len(text.split()) >= 2:
            filename = text.split(' ', 1)[1]
            restart_user_script(message, user_id, filename)
        elif text.startswith('logs ') and len(text.split()) >= 2:
            filename = text.split(' ', 1)[1]
            show_script_logs(message, user_id, filename)
        else:
            bot.send_message(message.chat.id, "Use /help to see available commands.")
        
    except Exception as e:
        print(f"Error in text handler: {e}")

@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    try:
        user_id = call.from_user.id
        update_user_activity(user_id)
        
        if call.data == "upload_file":
            bot.send_message(call.message.chat.id, "Send a Python (.py) file to upload.")
        
        elif call.data == "my_files":
            myfiles_command(call.message)
        
        elif call.data == "view_logs":
            logs_command(call.message)
        
        elif call.data == "help":
            help_command(call.message)
        
        elif call.data == "view_packages":
            packages_command(call.message)
        
        elif call.data == "view_status":
            status_command(call.message)
        
        elif call.data == "main_menu":
            start_command(call.message)
        
        elif call.data == "admin_panel":
            if is_admin(user_id):
                show_admin_panel(call.message)
            else:
                bot.answer_callback_query(call.id, "Admin access required.")
        
        elif call.data.startswith("manage_"):
            filename = call.data.replace("manage_", "")
            show_file_management(call.message, user_id, filename)
        
        elif call.data.startswith("run_"):
            filename = call.data.replace("run_", "")
            run_user_script(call.message, user_id, filename)
        
        elif call.data.startswith("stop_"):
            filename = call.data.replace("stop_", "")
            stop_user_script(call.message, user_id, filename)
        
        elif call.data.startswith("restart_"):
            filename = call.data.replace("restart_", "")
            restart_user_script(call.message, user_id, filename)
        
        elif call.data.startswith("delete_"):
            filename = call.data.replace("delete_", "")
            delete_user_file(call.message, user_id, filename)
        
        elif call.data.startswith("logs_"):
            filename = call.data.replace("logs_", "")
            show_script_logs(call.message, user_id, filename)
        
        elif call.data.startswith("install_"):
            filename = call.data.replace("install_", "")
            install_required_packages(call.message, user_id, filename)
        
        elif call.data.startswith("auto_install_"):
            filename = call.data.replace("auto_install_", "")
            auto_install_and_run(call.message, user_id, filename)
        
        elif call.data == "admin_system":
            system_command(call.message)
        
        elif call.data == "admin_users":
            show_user_management(call.message)
        
        elif call.data == "admin_settings":
            show_admin_settings(call.message)
        
        elif call.data == "admin_broadcast":
            broadcast_command(call.message)
        
        elif call.data == "toggle_free_mode":
            toggle_free_mode(call.message)
            show_admin_settings(call.message)
        
        elif call.data == "toggle_pip":
            togglepip_command(call.message)
            show_admin_settings(call.message)
        
        elif call.data == "broadcast_confirm":
            confirm_broadcast(call.message, user_id)
        
        elif call.data == "broadcast_cancel":
            if user_id in user_sessions:
                del user_sessions[user_id]
            bot.edit_message_text(
                "Broadcast cancelled.",
                call.message.chat.id,
                call.message.message_id
            )
        
        bot.answer_callback_query(call.id)
        
    except Exception as e:
        print(f"Callback error: {e}")
        try:
            bot.answer_callback_query(call.id, "Error processing request")
        except:
            pass

def show_file_management(message, user_id, filename):
    try:
        keyboard = types.InlineKeyboardMarkup()
        
        run_btn = types.InlineKeyboardButton("▶️ Run", callback_data=f"run_{filename}")
        stop_btn = types.InlineKeyboardButton("⏹ Stop", callback_data=f"stop_{filename}")
        restart_btn = types.InlineKeyboardButton("🔄 Restart", callback_data=f"restart_{filename}")
        logs_btn = types.InlineKeyboardButton("📋 Logs", callback_data=f"logs_{filename}")
        delete_btn = types.InlineKeyboardButton("🗑 Delete", callback_data=f"delete_{filename}")
        back_btn = types.InlineKeyboardButton("🔙 Back", callback_data="my_files")
        
        keyboard.row(run_btn, stop_btn, restart_btn)
        keyboard.row(logs_btn, delete_btn)
        keyboard.row(back_btn)
        
        script_key = f"{user_id}_{filename}"
        status = "🟢 Running" if script_key in running_processes else "🔴 Stopped"
        
        file_path = os.path.join(get_user_dir(user_id), filename)
        file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
        
        package_info = check_package_requirements(user_id, filename)
        package_status = ""
        if package_info.get('already_installed'):
            package_status = f"<b>Already installed:</b> {', '.join(package_info['already_installed'])}"
        elif package_info["success"] and package_info.get("packages"):
            package_status = f"<b>Requires:</b> {', '.join(package_info['packages'])}"
            install_btn = types.InlineKeyboardButton("📦 Install Packages", callback_data=f"install_{filename}")
            keyboard.add(install_btn)
        elif not package_info["success"] and "disallowed_packages" in package_info:
            package_status = f"<b>Restricted packages:</b> {', '.join(package_info['disallowed_packages'])}"
        else:
            package_status = "<b>No external dependencies</b>"
        
        file_info = f"""
<b>File Details</b>

<b>File:</b> <code>{escape_html(filename)}</code>
<b>Status:</b> {status}
<b>Size:</b> {file_size} bytes

{package_status}

<b>Select an action:</b>
        """
        
        bot.send_message(message.chat.id, file_info, reply_markup=keyboard)
    except Exception as e:
        print(f"Error in show_file_management: {e}")
        bot.send_message(message.chat.id, "Error loading file details.")

def show_script_logs(message, user_id, filename):
    try:
        log_content = get_log_tail(user_id, filename, 30)
        
        # Truncate if too long for Telegram
        if len(log_content) > 4000:
            log_content = log_content[:4000] + "\n... (truncated)"
        
        log_text = f"<b>Logs for:</b> <code>{escape_html(filename)}</code>\n\n<pre>{escape_html(log_content)}</pre>"
        
        keyboard = types.InlineKeyboardMarkup()
        refresh_btn = types.InlineKeyboardButton("🔄 Refresh", callback_data=f"logs_{filename}")
        back_btn = types.InlineKeyboardButton("🔙 Back", callback_data=f"manage_{filename}")
        
        keyboard.row(refresh_btn)
        keyboard.row(back_btn)
        
        try:
            bot.send_message(message.chat.id, log_text, reply_markup=keyboard)
        except Exception as e:
            # If still too long, truncate more
            if len(log_text) > 4096:
                log_content = log_content[:3000] + "\n... (truncated)"
                log_text = f"<b>Logs for:</b> <code>{escape_html(filename)}</code>\n\n<pre>{escape_html(log_content)}</pre>"
            bot.send_message(message.chat.id, log_text, reply_markup=keyboard)
    except Exception as e:
        print(f"Error in show_script_logs: {e}")
        bot.send_message(message.chat.id, "Error loading logs.")

def install_required_packages(message, user_id, filename):
    try:
        package_info = check_package_requirements(user_id, filename)
        
        if not package_info["success"]:
            if "disallowed_packages" in package_info:
                bot.send_message(
                    message.chat.id,
                    f"<b>❌ Package Installation Blocked</b>\n\n"
                    f"<b>Restricted packages:</b> {', '.join(package_info['disallowed_packages'])}\n\n"
                    f"Please remove these imports from your code."
                )
            else:
                bot.send_message(message.chat.id, f"{package_info['message']}")
            return
        
        if not package_info.get("packages"):
            bot.send_message(message.chat.id, "✅ All required packages are already installed!")
            return
        
        bot.send_message(
            message.chat.id,
            f"<b>📦 Installing {len(package_info['packages'])} packages...</b>\n\n"
            f"<b>Packages:</b> {', '.join(package_info['packages'])}\n\n"
            f"This may take a few minutes...",
        )
        
        result = install_packages_for_user(user_id, package_info["packages"])
        
        if result["success"]:
            keyboard = types.InlineKeyboardMarkup()
            run_btn = types.InlineKeyboardButton("▶️ Run Script", callback_data=f"run_{filename}")
            manage_btn = types.InlineKeyboardButton("⚙️ Manage", callback_data=f"manage_{filename}")
            keyboard.row(run_btn, manage_btn)
            
            bot.send_message(
                message.chat.id,
                f"<b>✅ Package Installation Complete!</b>\n\n{result['message']}\n\n"
                f"You can now run your script.",
                reply_markup=keyboard
            )
        else:
            bot.send_message(
                message.chat.id,
                f"<b>❌ Package Installation Failed</b>\n\n{result['message']}",
            )
            
    except Exception as e:
        print(f"Error in install_required_packages: {e}")
        bot.send_message(message.chat.id, f"Error installing packages: {str(e)}")

def auto_install_and_run(message, user_id, filename):
    try:
        package_info = check_package_requirements(user_id, filename)
        
        if not package_info["success"]:
            if "disallowed_packages" in package_info:
                bot.send_message(
                    message.chat.id,
                    f"<b>❌ Cannot Auto Install</b>\n\n"
                    f"<b>Restricted packages:</b> {', '.join(package_info['disallowed_packages'])}\n\n"
                    f"Please remove these imports from your code."
                )
            else:
                bot.send_message(message.chat.id, f"{package_info['message']}")
            return
        
        if package_info.get("packages"):
            bot.send_message(
                message.chat.id,
                f"<b>🚀 Auto Install & Run</b>\n\n"
                f"Installing {len(package_info['packages'])} packages...\n"
                f"Packages: {', '.join(package_info['packages'][:5])}{'...' if len(package_info['packages']) > 5 else ''}",
            )
            
            result = install_packages_for_user(user_id, package_info["packages"])
            
            if result["success"]:
                bot.send_message(
                    message.chat.id,
                    f"<b>✅ Packages Installed Successfully!</b>\n\n"
                    f"Now running your script...",
                )
                run_user_script(message, user_id, filename)
            else:
                bot.send_message(
                    message.chat.id,
                    f"<b>❌ Auto Install Failed</b>\n\n{result['message']}",
                )
        else:
            run_user_script(message, user_id, filename)
            
    except Exception as e:
        print(f"Error in auto_install_and_run: {e}")
        bot.send_message(message.chat.id, f"Auto install error: {str(e)}")

def run_user_script(message, user_id, filename):
    try:
        if not can_run_scripts(user_id):
            bot.send_message(message.chat.id, "❌ Script execution is currently restricted to admins and premium users.")
            return
        
        if not can_user_run_more_scripts(user_id):
            max_scripts = settings.get("max_concurrent_scripts", 10)
            bot.send_message(message.chat.id, f"❌ Maximum {max_scripts} concurrent scripts allowed.")
            return
        
        script_key = f"{user_id}_{filename}"
        
        if script_key in running_processes:
            bot.send_message(message.chat.id, "⚠️ Script is already running.")
            return
        
        user_dir = get_user_dir(user_id)
        script_path = os.path.join(user_dir, filename)
        
        if not os.path.exists(script_path):
            bot.send_message(message.chat.id, "❌ File not found.")
            return
        
        # Syntax check
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                code_content = f.read()
                compile(code_content, script_path, 'exec')
        except SyntaxError as e:
            error_msg = f"<b>❌ Syntax Error in</b> <code>{escape_html(filename)}</code>:\n\nLine {e.lineno}: {e.msg}\n\nPlease fix the error and upload again."
            bot.send_message(message.chat.id, error_msg)
            return
        except Exception as e:
            error_msg = f"<b>❌ Error compiling</b> <code>{escape_html(filename)}</code>:\n\n{str(e)}\n\nPlease fix the error and upload again."
            bot.send_message(message.chat.id, error_msg)
            return
        
        package_info = check_package_requirements(user_id, filename)
        if not package_info["success"] and "disallowed_packages" in package_info:
            keyboard = types.InlineKeyboardMarkup()
            manage_btn = types.InlineKeyboardButton("⚙️ Manage File", callback_data=f"manage_{filename}")
            keyboard.add(manage_btn)
            
            bot.send_message(
                message.chat.id,
                f"<b>❌ Cannot Run Script</b>\n\n"
                f"<b>Restricted packages detected:</b> {', '.join(package_info['disallowed_packages'])}\n\n"
                f"Please remove these imports from your code.",
                reply_markup=keyboard
            )
            return
        
        # Set environment for better compatibility
        env = os.environ.copy()
        env['PYTHONUNBUFFERED'] = '1'
        
        process = subprocess.Popen(
            [sys.executable, script_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            universal_newlines=True,
            encoding='utf-8',
            errors='replace',
            env=env
        )
        
        with process_lock:
            running_processes[script_key] = process
        
        log_thread = threading.Thread(target=log_script_output, args=(process, user_id, filename))
        log_thread.daemon = True
        log_thread.start()
        
        user_stats = get_user_stats(user_id)
        user_stats["executions"] += 1
        state["system_stats"]["total_executions"] += 1
        save_system_data()
        
        keyboard = types.InlineKeyboardMarkup()
        logs_btn = types.InlineKeyboardButton("📋 View Logs", callback_data=f"logs_{filename}")
        stop_btn = types.InlineKeyboardButton("⏹ Stop", callback_data=f"stop_{filename}")
        keyboard.row(logs_btn, stop_btn)
        
        bot.send_message(message.chat.id, 
            f"<b>✅ Script Started Successfully!</b>\n\n"
            f"File: <code>{escape_html(filename)}</code>\n"
            f"User: <code>{user_id}</code>\n"
            f"Process ID: <code>{process.pid}</code>\n"
            f"Started: <code>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</code>\n\n"
            f"<b>Use the buttons below to manage:</b>",
            reply_markup=keyboard
        )
        
    except Exception as e:
        print(f"Error starting script: {e}")
        state["system_stats"]["total_errors"] += 1
        user_stats = get_user_stats(user_id)
        user_stats["errors"] = user_stats.get("errors", 0) + 1
        save_system_data()
        bot.send_message(message.chat.id, f"❌ Error starting script: {str(e)}")

def stop_user_script(message, user_id, filename):
    try:
        script_key = f"{user_id}_{filename}"
        
        if script_key not in running_processes:
            bot.send_message(message.chat.id, "⚠️ Script is not running.")
            return
        
        process = running_processes[script_key]
        process.terminate()
        
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
        
        with process_lock:
            if script_key in running_processes:
                del running_processes[script_key]
        
        bot.send_message(message.chat.id, "🛑 Script stopped!")
        
    except Exception as e:
        print(f"Error stopping script: {e}")
        bot.send_message(message.chat.id, f"❌ Error stopping script: {str(e)}")

def restart_user_script(message, user_id, filename):
    try:
        script_key = f"{user_id}_{filename}"
        
        if script_key in running_processes:
            stop_user_script(message, user_id, filename)
            time.sleep(2)
        
        run_user_script(message, user_id, filename)
    except Exception as e:
        print(f"Error restarting script: {e}")

def delete_user_file(message, user_id, filename):
    try:
        user_dir = get_user_dir(user_id)
        file_path = os.path.join(user_dir, filename)
        log_path = get_user_log_file(user_id, filename)
        
        script_key = f"{user_id}_{filename}"
        if script_key in running_processes:
            stop_user_script(message, user_id, filename)
        
        if os.path.exists(file_path):
            os.remove(file_path)
        
        if os.path.exists(log_path):
            try:
                os.remove(log_path)
            except:
                pass
        
        user_stats = get_user_stats(user_id)
        if filename in user_stats.get("files", []):
            user_stats["files"].remove(filename)
        
        get_user_files(user_id)
        save_system_data()
        
        bot.send_message(message.chat.id, f"🗑 File <code>{escape_html(filename)}</code> deleted!")
        
    except Exception as e:
        print(f"Error deleting file: {e}")
        bot.send_message(message.chat.id, f"❌ Error deleting file: {str(e)}")

def show_admin_panel(message):
    user_id = message.from_user.id
    
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "❌ Admin access required.")
        return
    
    keyboard = types.InlineKeyboardMarkup(row_width=2)
    
    buttons = [
        types.InlineKeyboardButton("📊 System Stats", callback_data="admin_system"),
        types.InlineKeyboardButton("👥 User Management", callback_data="admin_users"),
        types.InlineKeyboardButton("⚙️ Bot Settings", callback_data="admin_settings"),
        types.InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast"),
        types.InlineKeyboardButton("🔙 Main Menu", callback_data="main_menu")
    ]
    
    keyboard.add(buttons[0], buttons[1])
    keyboard.add(buttons[2], buttons[3])
    keyboard.add(buttons[4])
    
    status = "🟢 ON" if settings.get("free_mode", True) else "🔴 OFF"
    system_stats = get_system_stats()
    
    admin_text = f"""
<b>Admin Panel</b>

<b>Current Settings:</b>
• Free Mode: {status}
• Max Scripts: {settings.get('max_concurrent_scripts', 10)}
• Auto Restart: {'🟢 ON' if settings.get('auto_restart', True) else '🔴 OFF'}
• Pip Install: {'🟢 ON' if settings.get('allow_pip_install', True) else '🔴 OFF'}

<b>System Resources:</b>
• Disk Usage: {system_stats['disk_percent']}% ({system_stats['disk_used']}GB / {system_stats['disk_total']}GB)

<b>Statistics:</b>
• Total Users: {len(state['user_stats'])}
• Running Scripts: {len(running_processes)}
• Total Uploads: {state['system_stats']['total_uploads']}
• Total Errors: {state['system_stats']['total_errors']}

<b>Select an option to manage:</b>
    """
    
    bot.send_message(message.chat.id, admin_text, reply_markup=keyboard)

def show_user_management(message):
    try:
        user_id = message.from_user.id
        if not is_admin(user_id):
            bot.send_message(message.chat.id, "❌ Admin access required.")
            return
        
        total_users = len(state["user_stats"])
        active_users = len([uid for uid, stats in state["user_stats"].items() 
                           if time.time() - stats["last_activity"] < 86400])
        
        keyboard = types.InlineKeyboardMarkup()
        back_btn = types.InlineKeyboardButton("🔙 Back", callback_data="admin_panel")
        keyboard.add(back_btn)
        
        bot.send_message(
            message.chat.id,
            f"<b>User Management</b>\n\n"
            f"• Total Users: {total_users}\n"
            f"• Active Users (24h): {active_users}\n"
            f"• Premium Users: {len(state['premium_users'])}\n"
            f"• Admin Users: {len(state['admins'])}\n\n"
            f"Use commands to manage users:\n"
            f"/addpremium user_id\n"
            f"/removepremium user_id\n"
            f"/addadmin user_id",
            reply_markup=keyboard
        )
    except Exception as e:
        print(f"Error in show_user_management: {e}")

def show_admin_settings(message):
    try:
        user_id = message.from_user.id
        if not is_admin(user_id):
            bot.send_message(message.chat.id, "❌ Admin access required.")
            return
        
        keyboard = types.InlineKeyboardMarkup()
        
        free_mode_btn = types.InlineKeyboardButton(
            f"{'🔴 Disable' if settings.get('free_mode', True) else '🟢 Enable'} Free Mode", 
            callback_data="toggle_free_mode"
        )
        pip_btn = types.InlineKeyboardButton(
            f"{'🔴 Disable' if settings.get('allow_pip_install', True) else '🟢 Enable'} Pip Install", 
            callback_data="toggle_pip"
        )
        back_btn = types.InlineKeyboardButton("🔙 Back", callback_data="admin_panel")
        
        keyboard.add(free_mode_btn)
        keyboard.add(pip_btn)
        keyboard.add(back_btn)
        
        settings_text = f"""
<b>Admin Settings</b>

<b>Current Settings:</b>
• Free Mode: {'🟢 ON' if settings.get('free_mode', True) else '🔴 OFF'}
• Pip Installation: {'🟢 ON' if settings.get('allow_pip_install', True) else '🔴 OFF'}
• Auto Restart: {'🟢 ON' if settings.get('auto_restart', True) else '🔴 OFF'}
• Max Concurrent Scripts: {settings.get('max_concurrent_scripts', 10)}
• Max File Size: {settings.get('max_file_size', 52428800) // 1024 // 1024}MB

<b>Toggle settings below:</b>
        """
        
        bot.send_message(message.chat.id, settings_text, reply_markup=keyboard)
    except Exception as e:
        print(f"Error in show_admin_settings: {e}")

def confirm_broadcast(message, user_id):
    try:
        if user_id not in user_sessions:
            return
        
        session = user_sessions[user_id]
        broadcast_message = session["message"]
        
        sent_count = 0
        failed_count = 0
        
        bot.edit_message_text(
            "Sending broadcast...",
            message.chat.id,
            message.message_id
        )
        
        for user_id_str in state["user_stats"]:
            try:
                bot.send_message(int(user_id_str), f"<b>📢 Broadcast from Admin:</b>\n\n{broadcast_message}")
                sent_count += 1
                time.sleep(0.1)  # Rate limiting
            except Exception as e:
                print(f"Failed to send to {user_id_str}: {e}")
                failed_count += 1
        
        del user_sessions[user_id]
        
        bot.edit_message_text(
            f"<b>✅ Broadcast Completed!</b>\n\n"
            f"• Sent: {sent_count}\n"
            f"• Failed: {failed_count}\n"
            f"• Total: {sent_count + failed_count}",
            message.chat.id,
            message.message_id,
        )
        
    except Exception as e:
        print(f"Error in confirm_broadcast: {e}")

def auto_restart_monitor():
    while True:
        try:
            scripts_to_restart = []
            
            with process_lock:
                for script_key, process in list(running_processes.items()):
                    if process.poll() is not None:
                        try:
                            user_id, filename = script_key.split('_', 1)
                            user_id = int(user_id)
                            
                            if settings.get("auto_restart", True) and can_run_scripts(user_id):
                                print(f"🔄 Auto-restarting: {filename} for user {user_id}")
                                scripts_to_restart.append((user_id, filename))
                                del running_processes[script_key]
                        except:
                            pass
            
            for user_id, filename in scripts_to_restart:
                try:
                    user_dir = get_user_dir(user_id)
                    script_path = os.path.join(user_dir, filename)
                    
                    if os.path.exists(script_path):
                        # Set environment for better compatibility
                        env = os.environ.copy()
                        env['PYTHONUNBUFFERED'] = '1'
                        
                        new_process = subprocess.Popen(
                            [sys.executable, script_path],
                            stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT,
                            text=True,
                            bufsize=1,
                            universal_newlines=True,
                            encoding='utf-8',
                            errors='replace',
                            env=env
                        )
                        
                        with process_lock:
                            running_processes[f"{user_id}_{filename}"] = new_process
                        
                        log_thread = threading.Thread(target=log_script_output, args=(new_process, user_id, filename))
                        log_thread.daemon = True
                        log_thread.start()
                        
                        print(f"✅ Auto-restarted: {filename} for user {user_id}")
                    
                except Exception as e:
                    print(f"❌ Auto-restart failed for {filename}: {e}")
            
            time.sleep(10)
            
        except Exception as e:
            print(f"❌ Monitor error: {e}")
            time.sleep(30)

def start_background_tasks():
    restart_thread = threading.Thread(target=auto_restart_monitor)
    restart_thread.daemon = True
    restart_thread.start()
    
    print("✅ Background tasks started")

def check_bot_token():
    """Check if bot token is properly set"""
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("❌ ERROR: Please set your BOT_TOKEN in the code!")
        return False
    
    try:
        if ADMIN_CHAT_ID == 123456789 or ADMIN_CHAT_ID == 7885936542:
            print("⚠️  WARNING: Using default ADMIN_CHAT_ID. Please set your actual admin chat ID.")
        return True
    except:
        return True

if __name__ == "__main__":
    print("🤖 Kirapy Hosting Bot - Starting...")
    print(f"📦 Supported Packages: {len(settings['allowed_packages'])}")
    print(f"⚡ Max Concurrent Scripts: {settings.get('max_concurrent_scripts', 10)}")
    print(f"📁 Max File Size: {settings.get('max_file_size', 52428800) // 1024 // 1024}MB")
    
    if not check_bot_token():
        exit(1)
    
    start_background_tasks()
    
    print(" Bot polling started...")
    print(" Ready to accept commands!")
    
    while True:
        try:
            bot.polling(none_stop=True, interval=1, timeout=60)
        except Exception as e:
            print(f"❌ Bot error: {e}")
            print("🔄 Restarting bot in 10 seconds...")
            time.sleep(10)
