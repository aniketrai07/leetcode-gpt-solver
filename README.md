# LeetCode GPT Solver (Practice Assistant)

A clean, aesthetic web app that:
- Fetches a LeetCode problem statement by **slug** (e.g., `two-sum`)
- Uses the **OpenAI API** to generate a **Python solution draft + explanation**
- Lets you **run your own custom tests** locally (since LeetCode hidden tests aren't available)
- Stores history + analytics in **SQLite**

> ✅ This project is designed as a **learning / practice assistant**.  
> ❌ It does **not** auto-submit to LeetCode (submitting for you can violate platform rules and assignment policies).

---

## 1) Setup

### Requirements
- Python 3.10+

### Install
```bash
cd leetcode_gpt_solver
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### Configure OpenAI key
Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
```

> You can change the model via `OPENAI_MODEL`.

---

## 2) Run
```bash
uvicorn app.main:app --reload
```

Open:
- http://127.0.0.1:8000

---

## 3) Notes
- LeetCode content is fetched using the public GraphQL endpoint.
- Sometimes LeetCode may rate-limit requests. If fetch fails, try again after a minute.
- For test execution, paste Python test calls in the UI (safe sandbox with timeouts).

---

## 4) Project Structure
```
leetcode_gpt_solver/
│-- app/
│   │-- main.py
│   │-- leetcode_client.py
│   │-- gpt_client.py
│   │-- db.py
│   │-- models.py
│   │-- services.py
│   │-- validators.py
│   │-- sandbox.py
│   └-- templates/
│       │-- base.html
│       │-- index.html
│       │-- result.html
│       │-- history.html
│       └-- analytics.html
│   └-- static/
│       │-- app.css
│       └-- app.js
│-- requirements.txt
│-- .env.example
│-- schema.sql
│-- LICENSE
```

---

## License
MIT
