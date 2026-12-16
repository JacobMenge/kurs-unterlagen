# Das Rezept für das Image des Konfigurators

FROM python:3.12-alpine

WORKDIR /app

# Programm, Versionsnummer und Preisliste ins Image kopieren
COPY konfigurator.py VERSION preisliste-2026.json ./

EXPOSE 8080

CMD ["python", "-u", "konfigurator.py"]
