# AlgoSys AI

An adaptive DSA learning platform built with TanStack Start, React, TypeScript, Django REST Framework and PostgreSQL.

## Local setup

1. Use Node.js 24 and Python 3.12. Run `npm ci` and `npm ci --prefix backend/judge --ignore-scripts` from the project root. Use the npm lockfiles for this snapshot.
2. Create a virtual environment at `backend/.venv`. Follow [the backend guide](backend/README.md) and [model provisioning](backend/KNOWLEDGE.md) for dependencies and the pinned CPU model. Create an empty PostgreSQL database and configure local credentials outside Git.
3. Copy the example environment files into your local setup as needed. The frontend uses `VITE_API_BASE_URL`. Keep all provider keys on the server. See [authentication](backend/AUTH.md), [private media](backend/PROFILE.md) and [Practice execution](backend/PRACTICE.md). Java and C++ require an external isolated judge.
4. In the backend directory, activate the environment. For a new blank database, run the following once.

```sh
python manage.py migrate
python manage.py seed_course
python manage.py seed_arrays
python manage.py seed_strings
python manage.py seed_searching
python manage.py seed_sorting
python manage.py seed_linked_lists
python manage.py seed_structures stack queue trees graphs hashing dp
python manage.py index_knowledge --dry-run
python manage.py index_knowledge
python manage.py check
```

5. Start Django with `python manage.py runserver 127.0.0.1:8000` and the frontend in a second terminal at the repository root with `npm run dev -- --port 8080`. Use the origin configured by `WEB_URL`. Run `npm run build` for a production build.

The source snapshot excludes local accounts, uploads, database files, cached model weights and credentials. The original project notes below describe the earlier Lovable workspace. They do not establish a connection to this new repository.

---

# Pixel Perfect Replica

Implement exactly the screenshot and nothing else

This project was built with [Lovable](https://lovable.dev).

## Build with Lovable

Continue developing this project in the [Lovable editor](https://lovable.dev/).

- **Ship faster**: describe what you want to build and Lovable handles the code.
- **Stay in sync**: every change made in Lovable is committed straight to this repository.
- **Full ownership**: this code is yours. Push to `main` on GitHub and your changes sync back into Lovable, ready for your next prompt.

## Development

Prefer working locally? You need Node.js and npm — [install with nvm](https://github.com/nvm-sh/nvm#installing-and-updating).

```sh
git clone <this-repository-url>
cd <repository-name>
npm i
npm run dev
```
