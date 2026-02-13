class RAGModule:
    def __init__(self):
        self.uploaded_context = ""
        self.current_file_name = None
    def retrieve_context(self, query):
        topic_map = {
            "matrix": "Matrices, Determinants, Inverse of Matrix, Adjoint, Cramer's Rule, Matrix Multiplication.",
            "matrices": "Matrices, Determinants, Inverse of Matrix, Adjoint, Cramer's Rule, Matrix Multiplication.",
            "integration": "Indefinite Integrals, Definite Integrals, Integration by Parts, Substitution Method.",
            "differentiation": "Chain Rule, Derivatives of Trig Functions, Maxima and Minima, Tangents and Normals.",
            "thermodynamics": "Laws of Thermodynamics, Entropy, Enthalpy, Carnot Engine, Gibbs Free Energy.",
            "optics": "Reflection, Refraction, Lens Formula, Prism, Wave Optics, Interference.",
            "python": "Lists, Dictionaries, Loops, Functions, Classes, Error Handling."
        }
        context = f"User Request: {query}."
        query_lower = query.lower()
        for key, subtopics in topic_map.items():
            if key in query_lower:
                context += f"\nFocus strictly on these sub-topics: {subtopics}"
        if self.uploaded_context:
            context += f"\n\n### REFERENCE MATERIAL ###\n{self.uploaded_context[:4000]}"
        return context + "\n\nCRITICAL: Ignore generic math. Generate questions ONLY for the specific topic requested above."
    def ingest_text(self, text):
        self.uploaded_context += text + "\n"