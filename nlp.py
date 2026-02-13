import re
import json
import ast

class NLPModule:
    def identify_intent(self, text):
        keywords = ['generate', 'create', 'make', 'test', 'exam', 'quiz', 'paper','give']
        if any(k in text.lower() for k in keywords):
            return "generate_paper"
        return "conversation"
    def extract_json(self, text):
        text = text.strip()
        start_idx = text.find('{')
        if start_idx == -1:
            return None
        stack = 0
        in_string = False
        escape = False
        for i, char in enumerate(text[start_idx:], start=start_idx):
            if escape:
                escape = False
                continue
            if char == '\\':
                escape = True
                continue
            if char == '"':
                in_string = not in_string
                continue
            if not in_string:
                if char == '{':
                    stack += 1
                elif char == '}':
                    stack -= 1
                    if stack == 0:
                        json_str = text[start_idx:i+1]
                        try:
                            return json.loads(json_str)
                        except json.JSONDecodeError:
                            try:
                                json_str_fixed = re.sub(r'(?<!:)//', '#', json_str)
                                json_str_fixed = json_str_fixed.replace("null", "None").replace("true", "True").replace("false", "False")
                                return ast.literal_eval(json_str_fixed)
                            except (ValueError, SyntaxError):
                                pass
                        return None
        return None