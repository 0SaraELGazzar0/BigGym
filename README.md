# BigGym

مساعد تدريب بيجاوب على أسئلة التمارين من كتابين، ويكتب اسم الكتاب ورقم الصفحة مع كل إجابة. الأسئلة والإجابات بالعربي أو الإنجليزي.

المشروع معمول بطريقة RAG: بيدوّر في الكتابين على الأجزاء المناسبة للسؤال، وبعدين الموديل يكتب الإجابة منها بس.

## المطلوب قبل ما تبدأ

- Python 3.12
- Git
- مفتاح Groq من <https://console.groq.com/keys>
- الكتابين بصيغة PDF. **مش موجودين على GitHub، اطلبهم من الفريق.**
- إنترنت أول مرة، عشان موديل البحث بينزل (حوالي 500 ميجا)

## التشغيل لأول مرة

كل الأوامر تتكتب من فولدر المشروع الرئيسي، مش من جوه `app`.

### 1. تنزيل المشروع

```
git clone https://github.com/0SaraELGazzar0/BigGym.git
cd BigGym
```

### 2. عمل البيئة

Windows (PowerShell):

```
python -m venv venv
venv\Scripts\activate
```

Mac / Linux:

```
python3 -m venv venv
source venv/bin/activate
```

لازم تظهر كلمة `(venv)` في أول السطر.

### 3. تنزيل المكتبات

```
python -m pip install -r requirements.txt
```

ممكن ياخد وقت. خلص لما يظهر `Successfully installed`.

### 4. إضافة الكتابين

اعمل فولدر اسمه `data` وحط فيه الملفين بنفس الأسماء دي:

```
data/
├── Delavier_s_Women_s_Strength_Training_Anatomy_Workouts.pdf
└── maran-illustrated-weight-training.pdf
```

### 5. إضافة مفتاح Groq

اعمل ملف اسمه `.env` في الفولدر الرئيسي من VS Code، واكتب فيه:

```
GROQ_API_KEY=your_key_here
```

من غير مسافات ولا علامات تنصيص. **ممنوع رفع الملف ده أو إرسال المفتاح لأي حد.**

### 6. بناء قاعدة البحث (ChromaDB)

شغّل الأوامر بالترتيب ده:

```
python -m app.ingest
python -m app.chunk
python -m app.index
```

| الأمر | بيعمل إيه | المفروض يظهر |
|---|---|---|
| `app.ingest` | يستخرج النص من الـ PDF | `Total pages: 665` |
| `app.chunk` | ينضّف النص ويقسّمه | `Chunks: 1173` |
| `app.index` | يحوّل النص لأرقام ويحفظه في `chroma_db` | `Saved chunks: 1173` |

الخطوة دي بتتعمل **مرة واحدة**، ومش بتتعاد غير لو الكتب أو طريقة التقسيم اتغيرت.

### 7. تشغيل الموقع

```
python -m uvicorn app.main:app --reload
```

استنى لحد ما يظهر `Application startup complete`، وافتح:

- الموقع: <http://127.0.0.1:8000>
- تجربة الـ API: <http://127.0.0.1:8000/docs>

للإيقاف: `Ctrl+C`

## التشغيل بعد أول مرة

```
venv\Scripts\activate
python -m uvicorn app.main:app --reload
```

## ملفات المشروع

| الملف | وظيفته |
|---|---|
| `app/config.py` | الإعدادات والمسارات واسم الموديل |
| `app/ingest.py` | استخراج النص من الـ PDF |
| `app/chunk.py` | التنضيف والتقسيم |
| `app/index.py` | بناء قاعدة ChromaDB |
| `app/search.py` | البحث عن أقرب 4 أجزاء للسؤال |
| `app/rag.py` | ترجمة السؤال، والبحث، وكتابة الإجابة |
| `app/main.py` | الـ API (FastAPI) |
| `static/index.html` | الواجهة |

الفولدرات `data` و`output` و`chroma_db` و`venv` وملف `.env` مش بيترفعوا على GitHub.

## مشاكل متوقعة

| المشكلة | الحل |
|---|---|
| `running scripts is disabled on this system` | اكتب `Set-ExecutionPolicy -Scope Process RemoteSigned` وبعدين فعّل البيئة تاني |
| `No module named 'app'` | اتأكد إنك في الفولدر الرئيسي، وشغّل بـ `python -m app.ingest` مش `python app\ingest.py` |
| `Total pages: 0` | الكتابين مش جوه `data` على طول |
| خطأ إن `gym_books` مش موجودة | شغّل خطوة 6 الأول |
| خطأ عن `api_key` | ملف `.env` ناقص أو اسم `GROQ_API_KEY` مكتوب غلط |
| "الخدمة مشغولة" في الموقع | بص على سطر `Groq error` في الـ Terminal. غالبًا المفتاح غلط أو الحد المجاني خلص |

## تنبيه

المعلومات للتثقيف. أي حد عنده ألم أو إصابة لازم يسأل دكتور قبل التمرين.
