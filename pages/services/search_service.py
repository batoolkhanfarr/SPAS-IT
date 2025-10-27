import re
import string
from pages.models import Project
from langchain_huggingface import HuggingFaceEmbeddings
from pinecone_text.sparse import BM25Encoder
from langchain_community.retrievers import PineconeHybridSearchRetriever
from .index_setup import create_or_get_index
from nltk.corpus import stopwords
import nltk


import cohere
from dotenv import load_dotenv
import os

load_dotenv()

class SearchService:
    _instance = None  # خاصية كلاس تخزن النسخة الوحيدة

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SearchService, cls).__new__(cls)
            # تهيئة المتغير _initialized لمنع إعادة التهيئة لاحقاً
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return  # إذا تم التهيئة من قبل، لا تفعل شيئاً
        self.index = create_or_get_index()
        self.embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        self.bm25 = BM25Encoder()
        self.reranker = cohere.Client(api_key=os.getenv("COHERE_API_KEY"))
        self.stop_words = set(stopwords.words("english"))
        self._fit_bm25()
        self._initialized = True

    def preprocess_text(self, text, aggressive=True):
        if not text:
            return ""
        text = text.lower()
        text = re.sub(r"\s+", " ", text)
        text = text.translate(str.maketrans("", "", string.punctuation))
        tokens = text.split()
        
        if aggressive:
            tokens = [t for t in tokens if t not in self.stop_words]

        return " ".join(tokens)

    def _fit_bm25(self):
        projects = Project.objects.prefetch_related('student_set').select_related('supervisor', 'department')
        texts_for_bm25 = []

        for p in projects:
            students = p.student_set.all()
            students_names = [s.full_name.strip() for s in students if s.full_name]

            project_title = self.preprocess_text(p.project_title or "")
            abstract = self.preprocess_text(p.abstract or "")
            tech = (p.tech_used_type or "").strip().lower()
            supervisor = p.supervisor.full_name.strip() if p.supervisor else ""
            department = p.department.dep_name.strip() if p.department else ""
            grade = (p.grade or "").strip()

            combined_text = " ".join([
                project_title,
                abstract,
                tech,
                supervisor,
                department,
                grade,
                " ".join(students_names)
            ])
            texts_for_bm25.append(combined_text)

        self.bm25.fit(texts_for_bm25)

    def upsert_projects(self):
        projects = Project.objects.prefetch_related('student_set').select_related('supervisor', 'department')
        projects_data = []

        texts_for_embedding = []
        texts_for_bm25 = []

        for p in projects:
            students = p.student_set.all()
            students_names = [s.full_name.strip() for s in students if s.full_name]

            project_title = self.preprocess_text(p.project_title or "")
            abstract = self.preprocess_text(p.abstract or "")
            tech = (p.tech_used_type or "").strip().lower()
            supervisor = p.supervisor.full_name.strip() if p.supervisor else ""
            department = p.department.dep_name.strip() if p.department else ""
            grade = (p.grade or "").strip()

            embedding_text = (
                f"The project is titled '{project_title}'. "
                f"It is about {abstract}. "
                f"The technologies used in this project include {tech}. "
                f"It was supervised by Dr. {supervisor}. "
                f"The students who worked on it are: {'; '.join(students_names)}. "
                f"It belongs to the {department} department. "
                f"The project received a grade of {grade}."
            )

            bm25_text = " ".join([
                project_title,
                abstract,
                tech,
                supervisor,
                department,
                grade,
                " ".join(students_names)
            ])

            texts_for_embedding.append(embedding_text)
            texts_for_bm25.append(bm25_text)

            projects_data.append({
                "project_id": p.project_id,
                "project_title": project_title,
                "abstract": abstract,
                "tech_used_type": tech,
                "supervisor_full_name": supervisor,
                "department_name": department,
                "grade": grade,
                "students_full_names": students_names,
            })

        # إعادة تدريب BM25
        self.bm25.fit(texts_for_bm25)

        # إنشاء الفكتورات
        dense_vectors = self.embeddings.embed_documents(texts_for_embedding)
        sparse_vectors = self.bm25.encode_documents(texts_for_bm25)

        vectors_to_upsert = []
        for i, p in enumerate(projects_data):
            vectors_to_upsert.append({
                "id": str(p["project_id"]),
                "values": dense_vectors[i],
                "sparse_values": sparse_vectors[i],
                "metadata": {
                    **projects_data[i],
                    "page_content": texts_for_embedding[i],
                    "context": texts_for_embedding[i]
                }
            })

        self.index.upsert(vectors=vectors_to_upsert)

    def search(self, query, top_k=10, rerank=True):
        clean_query = self.preprocess_text(query, aggressive=False)

        retriever = PineconeHybridSearchRetriever(
            embeddings=self.embeddings,
            sparse_encoder=self.bm25,
            index=self.index,
            alpha=0.5,
            top_k=top_k
        )

        initial_results = retriever.invoke(clean_query,k=20)



        if not rerank or len(initial_results) == 0:
            return initial_results[:top_k]
        print(f"Number of initial results: {len(initial_results)}")

        # إعداد قائمة للـ reranking
        docs_for_rerank = [res.metadata["page_content"] for res in initial_results]

        # استخدام Cohere Reranker
        rerank_results = self.reranker.rerank(
            query=query,
            documents=docs_for_rerank,
            top_n=top_k,
            model="rerank-english-v3.0"
        )

        
        # إعادة ترتيب النتائج الأصلية حسب rerank
        reranked_results = [
            initial_results[res.index]
            for res in rerank_results.results
            #if res.relevance_score >= 0.15  # ← هنا بتحط الـ threshold
        ]

        print("Number of reranked results:", len(reranked_results))

        return reranked_results
    