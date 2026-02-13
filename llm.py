import ollama
import urllib.request

class LLMModule:
    def __init__(self, model_name="llama3.1:8b"):
        self.model_name = model_name
    def check_connection(self):
        try:
            urllib.request.urlopen("http://localhost:11434", timeout=1)
            return True
        except:
            return False
    def list_models(self):
        try:
            models_info = ollama.list()
            return [m['name'] for m in models_info.get('models', [])]
        except:
            return ["mistral:7b", "llama2", "llama3.1:8b"]
    def chat(self, messages):
        try:
            print(f"DEBUG: Sending request to {self.model_name}...")
            options = {"num_ctx": 8192, "num_predict": -1, "temperature": 0.2}
            response = ollama.chat(model=self.model_name, messages=messages, options=options)
            print("DEBUG: Response received from LLM.")
            return response['message']['content']
        except Exception as e:
            raise Exception(f"LLM Connection Error: {e}")