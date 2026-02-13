import json
class QuestionPaperLogic:
    def build_system_prompt(self, intent, context_info=""):
        if intent == "conversation":
            base_prompt = """
You are an intelligent academic assistant.
Engage in helpful, natural conversation with the user.
"""
            if context_info:
                base_prompt += f"\n### CONTEXT FROM UPLOADED FILE ###\n{context_info}\n\nUse the above context to answer the user's question."
            return base_prompt + "\nDo NOT generate JSON unless explicitly asked for a test, quiz, or exam."
        return f"""
You are an expert academic examiner.
Your goal is to generate question papers in strict JSON format.

### 1. ASSUMPTION BLOCKER (CRITICAL) ###
- **Sections**: Default to NO sections (flat list) unless explicitly requested.
- **MCQs**: Default to NO MCQs unless explicitly requested.
- **Bloom's/Answers**: Default to NO Bloom's levels, NO answers, NO explanations unless explicitly requested.
- **Format**: Output ONLY what is requested.

### 2. STRICT RULES ###
- **ACCURACY**: Ensure questions are mathematically correct.
- **NO CODE**: Output ONLY valid JSON.
- **TOPIC**: Stay strictly within: {context_info}

### JSON STRUCTURE ###
Output a JSON object with:
- "title": Paper title
- "total_marks": Total marks
- "questions": Array of question objects (OR "sections" if requested).
  - Question fields: "id", "question", "options" (List for MCQ, null otherwise), "marks".
  - Include "answer", "explanation", "blooms_level" ONLY if requested.

### INSTRUCTIONS ###
- If MCQs requested: Exactly 4 options.
- If Descriptive: "options" is null.
- Ensure the sum of marks equals "total_marks".

### EXAM SPECIFICATIONS (HIGHEST PRIORITY) ###
{context_info}
"""
    def get_examiner_prompt(self, user_request, context_info):
        return f"""
You are Agent 1: The Chief Examiner.
Your task is to PLAN the exam structure based on strict user constraints.

USER REQUEST: {user_request}
CONTEXT: {context_info}

### 1. ASSUMPTION BLOCKER (CRITICAL) ###
- **Sections**: Default to NO sections (flat list) unless explicitly requested (e.g., "Section A", "Part 1").
- **MCQs**: Default to NO MCQs unless explicitly requested.
- **Bloom's/Answers**: Default to NO Bloom's levels, NO answers, NO explanations unless explicitly requested.

### 2. PARAMETER EXTRACTION & VERIFICATION ###
- Extract: Total Marks, Marks Per Question, Question Count, Question Types.
- **Math Check**: count * marks_per_question MUST equal total_marks.
- If parameters are missing (e.g., marks, question type) or contradictory -> Output "clarification_needed".
- If user asks for "Everything" or "Full paper" without specific details -> Output "clarification_needed".

### OUTPUT FORMAT (JSON ONLY) ###
Scenario A: Valid Plan
{{
  "title": "Exam Title",
  "total_marks": 20,
  "include_answers": false,
  "include_blooms": false,
  "structure_type": "flat",  // "flat" or "sections"
  "blueprint": [
    {{
      "type": "Descriptive", // STRICTLY requested types only
      "count": 4,
      "marks_per_question": 5,
      "topics": ["Topic A"]
    }}
  ]
}}

Scenario B: Missing/Contradictory Info
{{
  "clarification_needed": "Please specify the question type and marks per question."
}}
"""
    def get_setter_prompt(self, blueprint):
        return f"""
You are Agent 2: The Question Setter.
Your task is to generate the full exam content based STRICTLY on the Examiner's Blueprint.

BLUEPRINT:
{json.dumps(blueprint, indent=2)}

### GENERATION RULES ###
1. **Structure**:
   - If `structure_type` is "flat", output `{{ "questions": [...] }}`.
   - If `structure_type` is "sections", output `{{ "sections": [ {{ "sectionName": "...", "questions": [...] }} ] }}`.
2. **Question Types**:
   - **MCQ**: Must have "options" array with exactly 4 realistic choices. Only ONE correct answer.
   - **Descriptive/Numerical**: "options" MUST be null. NO options.
3. **Content Constraints**:
   - **Answers/Explanations**: Generate ONLY if `include_answers` is true. Otherwise, omit or set to null.
   - **Bloom's**: Generate ONLY if `include_blooms` is true.
   - **No Extra Headers**: Do not add instructions unless requested.

JSON Schema:
{{
    "title": "Paper Title",
    "total_marks": 100,
    "questions": [ ... ] // OR "sections": [ ... ]
}}
"""
class ValidationModule:
    def validate_structure(self, data):
        if not isinstance(data, dict):
            return False
        has_questions = "questions" in data and isinstance(data["questions"], list)
        has_sections = "sections" in data and isinstance(data["sections"], list)
        return has_questions or has_sections
    def validate_marks(self, data):
        try:
            total = int(data.get("total_marks", 0))
            current_sum = 0
            questions = []
            if 'sections' in data:
                for sec in data['sections']:
                    questions.extend(sec.get('questions', []))
                    questions.extend(sec.get('caseStudies', []))
            else:
                questions = data.get('questions', [])
            for q in questions:
                current_sum += int(q.get("marks", 0))
            return total == current_sum, total, current_sum
        except Exception:
            return False, 0, 0