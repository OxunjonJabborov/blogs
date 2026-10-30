# blogs
Odamlarning o'zlari haqida yozadigan narsalari

## Ishga tushirish

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env   # DATABASE_URL va SECRET_KEY majburiy
.venv/bin/alembic upgrade head
.venv/bin/uvicorn main:app --reload
```

## Testlar

```bash
.venv/bin/pytest
```
