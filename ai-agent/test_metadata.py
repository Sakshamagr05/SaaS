from sqlmodel import SQLModel
import models

for table_name in SQLModel.metadata.tables:
    print(table_name)

print("\nTotal tables:", len(SQLModel.metadata.tables))