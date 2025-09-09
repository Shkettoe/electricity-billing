from io import StringIO
import chardet
import csv
import logging
import pandas as pd
from fastapi import UploadFile, HTTPException
from utils.constants import (
    ENERGY,
    DATE_AND_TIME,
    DYNAMIC_COST,
    COLUMN_NAMES,
    ALLOWED_TYPES,
    ALLOWED_EXTENSIONS,
    DEFAULT_DECIMAL,
    DEFAULT_DELIMITER,
)


def validate_document(file: UploadFile) -> UploadFile:
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Invalid file type")
    if file.filename.split(".")[-1] not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Invalid file extension")
    return file


def validate_data(df: pd.DataFrame) -> pd.DataFrame:
    try:
        df_clean = df.copy()

        df_clean[DATE_AND_TIME] = pd.to_datetime(
            df_clean[DATE_AND_TIME], errors="coerce", utc=True
        )
        df_clean[ENERGY] = pd.to_numeric(df_clean[ENERGY], errors="coerce")
        df_clean[DYNAMIC_COST] = pd.to_numeric(df_clean[DYNAMIC_COST], errors="coerce")
        df_clean = df_clean.dropna()

        return df_clean
    except Exception as e:
        logging.warning(f"Couldn't process dataframe: {e}")
        return df


def detect_delimiter(file: UploadFile, encoding: str) -> str:
    sniffer = csv.Sniffer()
    try:
        dialect = sniffer.sniff(file.file.read().decode(encoding))
        delimiter = dialect.delimiter
    except Exception:
        logging.warning("Couldn't detect delimiter. Resorting to ;")
        delimiter = ";"
    finally:
        file.file.seek(0)
    return delimiter


def detect_encoding(file: UploadFile) -> str:
    try:
        enc = chardet.detect(file.file.read())["encoding"]
        if enc is None:
            logging.warning("Encoding couldn't be detected. Resorting to UTF-8")
            enc = "UTF-8"
    except Exception:
        logging.warning("Couldn't detect encoding. Resorting to UTF-8")
        enc = "UTF-8"
    finally:
        file.file.seek(0)
    return enc


def pandas_read(file: UploadFile, delimiter: str, encoding: str) -> pd.DataFrame:
    try:
        return pd.read_csv(
            file.file,
            encoding=encoding,
            engine="python",
            delimiter=delimiter,
            # TODO handle decimals dynamically
            decimal=DEFAULT_DECIMAL,
            header=None,
            names=COLUMN_NAMES,
        )
    except Exception as e:
        logging.warning(f"Couldn't read as csv. Trying to read as excel: {e}")
        return pd.read_excel(file.file, header=None, names=COLUMN_NAMES)


def dataframe_from_csv(content: str):
    invalidated_content = pd.read_csv(
        StringIO(content),
        delimiter=DEFAULT_DELIMITER,
        decimal=DEFAULT_DECIMAL,
        # names=COLUMN_NAMES,
        # header=None,
    )
    validated_content = validate_data(invalidated_content)
    return validated_content


def process_document(file: UploadFile):
    encoding = detect_encoding(file)
    delimiter = detect_delimiter(file, encoding)
    df = pandas_read(file, delimiter, encoding)
    df = validate_data(df)
    return df
