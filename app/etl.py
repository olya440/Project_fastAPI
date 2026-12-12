import csv
from datetime import datetime
from pathlib import Path

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import BASE_DIR #корень проекта
from app.models.beavers import Beavers
from app.models.etl_run import EtlRun

#папки для файлов
DATA_DIR = BASE_DIR / "app" / "data" #папака для файлов
UPLOAD_DIR = DATA_DIR / "uploads" #папка для загруженных пользователем файлов
SAMPLE_CSV = DATA_DIR / "sample" / "beavers.csv" #файл для демонстрации

#извлечечние
def extract_csv(path: Path):
    with path.open(encoding='utf-8') as f:
        return list(csv.DictReader(f)) #возвращает список словарей

#конвертация (строку в число)
def parse_number(v):
    s = str(v).strip() if v is not None else ""
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None

#преобразование (валидация и очистка)
def transform_dataframe(raw: pd.DataFrame):
    df = raw.copy()
    df["name"] = df["name"].astype(str).str.strip()

    for col in ["weight", "age"]:
        df[col] = pd.Series([parse_number(v) for v in df[col]])

    valid = df["name"].ne("") & df["name"].str.lower().ne("nan")
    for col in ["weight", "age"]:
        valid &= df[col].notna() #все условия должны выполняиться одновременно

    valid &= df["weight"].between(0, 40)
    valid &= df["age"].between(0, 25)

    rejected = df[~valid] #отклоненные строки
    ok = df[valid] #валидные строки

    clean = ok.groupby("name")[["weight", "age"]].max() #защита от дубликатов
    return clean, rejected

#загрузка
def load_beavers(db: Session, beavers: pd.DataFrame, user_id: int):
    existing = {n.strip() for n in db.scalars(select(Beavers.name))} #множество имён всех бобров, которые уже есть в базе
    new = beavers.loc[~beavers.index.isin(existing)]

    db.add_all([
        Beavers(
            name=row.Index,
            weight=float(row.weight),
            age=int(row.age),
            updated_by_id=user_id,
        )
        for row in new.itertuples() #проход по каждой строке в датафрейм
    ])


def create_run(db: Session, mode: str, path: str, user_id: int):
    #mode - строковый флаг режима запуска
    run = EtlRun(mode=mode, source_filename=path, started_by_id=user_id)
    db.add(run)
    db.commit()
    return run


def fail_run(db: Session, run: EtlRun, error: Exception):
    run.error = str(error)
    run.status = "failed"
    run.finished_at = datetime.now()
    db.commit()


def finish_run(db: Session, run: EtlRun, extracted: pd.DataFrame, loaded: pd.DataFrame):
    run.finished_at = datetime.now()
    run.status = "finished"
    run.rows_extracted = len(extracted)
    run.rows_rejected = len(loaded)
    db.commit()

#главный пайплайн
def run_etl(db: Session, path: Path, user_id: int):
    run = create_run(db, "etl", path.name, user_id)
    try:
        rows = extract_csv(path) #читаем файл
        clean, rejected = transform_dataframe(
            pd.DataFrame(rows, columns=['name', 'weight', 'age'])
        )
        load_beavers(db, clean, user_id)
        finish_run(db, run, rows, rejected)
    except Exception as e:
        fail_run(db, run, e)
    return run


def save_upload(filename: str, payload: bytes) -> Path:
    safe_name = Path(filename).name
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S") #добавляет к имени дату и время, чтобы не перезаписывать одноимённые файлы
    target = UPLOAD_DIR / f"{stamp}_{safe_name}"
    target.write_bytes(payload) #сохраняет файл на диск
    return target

#список доступных источников
def list_sources():
    sources = ["sample"]
    if UPLOAD_DIR.exists():
        sources += sorted(p.name for p in UPLOAD_DIR.iterdir() if p.is_file()) #перебирает элементы папки
    return sources

#файл для возврата
def resolve_source(name: str) -> Path:
    if name and name != "sample":
        candidate = UPLOAD_DIR / Path(name).name
        if candidate.exists():
            return candidate
    return SAMPLE_CSV