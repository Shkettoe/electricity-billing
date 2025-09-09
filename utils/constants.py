ALLOWED_TYPES = [
    "text/csv",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "application/vnd.ms-excel",
    "application/vnd.oasis.opendocument.spreadsheet",
]
ALLOWED_EXTENSIONS = ["csv", "xlsx", "xls", "ods"]

DATE_AND_TIME = "date_and_time"
ENERGY = "energy"
DYNAMIC_COST = "dynamic_cost"

DTYPE_DICT = {
    DATE_AND_TIME: "object",
    ENERGY: "float",
    DYNAMIC_COST: "float",
}

COLUMN_NAMES = [DATE_AND_TIME, ENERGY, DYNAMIC_COST]
DEFAULT_DECIMAL = ","
DEFAULT_DELIMITER = ";"
