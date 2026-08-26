import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from anonymizer import anonymize_documents
from langchain_core.documents import Document

docs = [Document(page_content='Contactez Jean Dupont au 06 12 34 56 78, jean.dupont@test.com. ' * 20) for _ in range(10)]
t = time.time()
anonymize_documents(docs)
print('Temps pour 10 docs de test:', time.time() - t, 's')