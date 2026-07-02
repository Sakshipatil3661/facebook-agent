def load_company_info():
    with open("knowledge/company.txt", "r", encoding="utf-8") as f:
        return f.read()