from pathlib import Path

from fastapi.templating import Jinja2Templates

TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates" #склеиваем пути (.resolve() — делает путь абсолютным)
templates = Jinja2Templates(directory=TEMPLATE_DIR) #объект для рендеринга