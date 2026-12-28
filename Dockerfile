# Railway serves the built site in docs/ (run python3 build.py before committing).
FROM caddy:2-alpine
COPY docs /srv
CMD ["sh", "-c", "caddy file-server --root /srv --listen :${PORT:-8080}"]
