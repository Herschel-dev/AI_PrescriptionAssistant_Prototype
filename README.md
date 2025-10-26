# 💊 Smart Drug Interaction Checker (AI Prescription Assistant)     

> “Preventing harmful drug combinations using AI.”

---

## 🧭 Core Concept

When a patient is prescribed multiple medicines, some combinations can interact negatively — causing dangerous side effects or reducing drug effectiveness.

Your AI system:
1. Takes medicine names (typed or uploaded from prescription)
2. Checks for known harmful interactions
3. Displays risk level, side effects, and safer alternatives
4. Optionally gives a summary explanation using NLP

---

## ⚙️ How It Works (Architecture Overview)

**Flow:**
```

User → Medicine Input (text / prescription image)
↓
AI Parser (extract drug names using NLP or OCR)
↓
Drug Database Lookup (DrugBank / OpenFDA / custom dataset)
↓
Interaction Engine (rule-based + AI explanation)
↓
Result Dashboard → Risk Level + Side Effects + Advice

````

---

## 💡 Key Features

| Feature | Description | Complexity |
|----------|--------------|-------------|
| 🧾 Text input | User enters drug names manually (e.g., “Paracetamol + Ibuprofen”) | Easy |
| 📄 Prescription reader | OCR reads handwritten or scanned prescription | Medium |
| ⚠️ Interaction checker | Detects if any combo has a harmful reaction | Easy |
| 💬 AI explainer | NLP generates patient-friendly message (e.g., “This combo may cause stomach bleeding”) | Medium |
| 💊 Safer alternative suggestions | Suggests substitute drug (based on class or purpose) | Medium |
| 🧠 Chatbot mode | “Can I take paracetamol with azithromycin?” → AI answers | Bonus |

---

## 🧰 Tech Stack

| Layer | Tools |
|--------|-------|
| Backend (AI logic) | Python + Pandas + rule-based matching |
| NLP / Chat Interface | LangChain + OpenAI API / HuggingFace models |
| Frontend | Streamlit (simple) or React (modern UI) |
| OCR (optional) | pytesseract or EasyOCR |
| Dataset | DrugBank CSV, OpenFDA API, or a custom dictionary JSON |

---

## 🧠 Dataset Sources

1. **DrugBank Database** → [https://go.drugbank.com/releases/latest](https://go.drugbank.com/releases/latest)  
   Contains drug–drug interactions and severity levels.

2. **OpenFDA Drug Interaction API** → [https://open.fda.gov/apis/drug/interaction/](https://open.fda.gov/apis/drug/interaction/)  
   JSON-based, public REST API.

3. **Simplified Mock Dataset Example**
   ```json
   {
     "Paracetamol": {
       "interactions": {
         "Ibuprofen": {
           "severity": "Moderate",
           "effect": "May increase risk of stomach bleeding",
           "alternative": "Use paracetamol alone if possible"
         }
       }
     },
     "Warfarin": {
       "interactions": {
         "Aspirin": {
           "severity": "Severe",
           "effect": "Increased bleeding risk",
           "alternative": "Consult doctor before combining"
         }
       }
     }
   }


---

## 🧱 Step-by-Step Build Roadmap

### Step 1: Environment Setup

```bash
pip install streamlit pandas requests openai pytesseract
```
---

### Step 2: Create Drug Database

* Either use the DrugBank CSV → convert to JSON
* Or build your own mini dataset (20–50 common drugs + interactions)

### Step 3: Backend Logic

Logic lives in `utils/interaction_checker.py`.

### Step 4: Frontend (Streamlit)

Runs through `app.py`.

### Step 5: Optional NLP Layer

Add OpenAI or HuggingFace model for AI-generated explanations.

---

## 🧩 Example Output

**Input:**
`Paracetamol, Ibuprofen, Aspirin`

**Output:**

```
⚠️ Paracetamol + Ibuprofen (Moderate): May increase stomach bleeding risk.
💡 Alternative: Use only Paracetamol if possible.

❌ Aspirin + Ibuprofen (Severe): Both are NSAIDs and can cause stomach ulcers.
```

---

## 📁 Suggested Folder Structure

```
smart-drug-interaction-checker/
│
├── app.py
├── drug_db.json
├── requirements.txt
└── utils/
    └── interaction_checker.py
```

---

## 🚀 Future Improvements

* Chatbot Q&A mode
* Mobile-friendly frontend
* Symptom-to-prescription explanation
* Real-time API integration with hospital systems



---

## 🧩 In summary:

| Type | File | What to put |
|------|------|-------------|
| 📘 **Documentation** | `README.md` | The markdown above (full project plan, explanation, architecture, features) |
| 💻 **Code** | `app.py`, `utils/interaction_checker.py`, etc. | Actual runnable Python logic |
| 🧬 **Data** | `drug_db.json` | Mock dataset (your mini interaction database) |

---

