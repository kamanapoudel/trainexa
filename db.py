import pysondb

def init_databases():
    return {
        "test_results_db": pysondb.getDb("test_results.json"),
        "questions_db": pysondb.getDb("questions.json"),
        "documents_db": pysondb.getDb("documents.json"),
        "users_db": pysondb.getDb("users.json"),
        "courses_db": pysondb.getDb("courses.json")
    }
