from app import etl


def test_resolve_source_uses_upload_or_sample(tmp_path, monkeypatch):
    #tmp_path — встроенная фикстура pytest. Она создаёт уникальную временную папку для каждого теста
    #monkeypatch — встроенная фикстура pytest. Она позволяет временно подменить (подменить = "monkey patch") любую переменную или функцию
    # создаем временные папки и файлы для теста
    uploads = tmp_path / "uploads" #создаёт путь к папке uploads
    uploads.mkdir() #создаёт эту папку
    uploaded_file = uploads / "custom_beavers.csv"
    uploaded_file.write_text("name,weight,age\n", encoding="utf-8") #создаёт файл и записывает в него строку "name,weight,age\n"

    #аналогично создаём эталонный файл
    sample_file = tmp_path / "sample.csv"
    sample_file.write_text("name,weight,age\n", encoding="utf-8")

    #подменяем пути в модуле etl на временные
    monkeypatch.setattr(etl, "UPLOAD_DIR", uploads)
    monkeypatch.setattr(etl, "SAMPLE_CSV", sample_file)

    #если файл есть в uploads — берем его
    assert etl.resolve_source("custom_beavers.csv") == uploaded_file

    #если файла нет — берем эталонный sample
    assert etl.resolve_source("some_wrong.csv") == sample_file