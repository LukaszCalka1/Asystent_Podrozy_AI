# Asystent Podróży AI

Projekt zaliczeniowy na przedmiot Uczenie Maszynowe zawierający integrację LLM.

## Wymagania

- Docker Desktop (Docker Engine + Docker Compose)
- klucz API Gemini z [Google AI Studio](https://aistudio.google.com/apikey)

Uruchomienie odbywa się wyłącznie przez Dockera.

## Uruchomienie lokalne

1. Sklonuj repozytorium i wejdź do katalogu projektu.
2. Skopiuj plik z przykładową konfiguracją:

```bash
copy .env.example .env
```

W PowerShell możesz też użyć:

```powershell
Copy-Item .env.example .env
```

3. Otwórz `.env` i wklej klucz:

```
GEMINI_API_KEY=twoj_klucz
GEMINI_MODEL=gemini-2.0-flash
```

4. Zbuduj i uruchom kontener:

```bash
docker compose up --build
```

5. Otwórz aplikację: [http://localhost:8000](http://localhost:8000)

Dokumentacja API (Swagger): [http://localhost:8000/docs](http://localhost:8000/docs)

Healthcheck: [http://localhost:8000/api/health](http://localhost:8000/api/health)

## Zatrzymanie

```bash
docker compose down
```
