import re
import string
from nltk.corpus import stopwords
from pages.models import Project
from langchain_huggingface import HuggingFaceEmbeddings
from .index_setup import create_or_get_index
from dotenv import load_dotenv

load_dotenv()

class SimilarityService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SimilarityService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self.index = create_or_get_index()
        self.embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        self.stop_words = set(stopwords.words('english'))
        self._initialized = True

    def preprocess_text(self, text):
        text = text or ""
        text = text.lower()
        text = re.sub(r'<[^>]+>', ' ', text)  
        text = text.translate(str.maketrans('', '', string.punctuation))  
        text = re.sub(r'\s+', ' ', text).strip()  
        tokens = text.split()
        tokens = [word for word in tokens if word not in self.stop_words]
        return " ".join(tokens)

    def upsert_projects(self):
        projects = Project.objects.filter(approved="approved")
        vectors = []
        for project in projects:
            content = self.preprocess_text(project.abstract)
            embedding = self.embeddings.embed_query(content)
            vectors.append({
                "id": str(project.project_id),
                "values": embedding,
                "metadata": {
                    "project_title": project.project_title or "",
                    "abstract": project.abstract or "",
                    "page_content": content
                }
            })

        if vectors:
            self.index.upsert(vectors=vectors)

    def find_similar_projects(self, query_text, top_k=5):
        preprocessed = self.preprocess_text(query_text)
        embedding = self.embeddings.embed_query(preprocessed)
        results = self.index.query(
            vector=embedding,
            top_k=top_k,
            include_metadata=True
        )
        return results.get('matches', [])
