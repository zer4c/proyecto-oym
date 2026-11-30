FROM node:24-slim AS portada
WORKDIR /proyecto/landing
RUN corepack enable
COPY landing/package.json landing/pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile
COPY landing/ ./
RUN pnpm build

FROM python:3.13-slim
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    RECICLAEDU_DB=/datos/db.sqlite3 \
    RECICLAEDU_MEDIA_ROOT=/datos/archivos
WORKDIR /proyecto/ResiduosSolidos
COPY ResiduosSolidos/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY ResiduosSolidos/ ./
COPY --from=portada /proyecto/landing/dist /proyecto/landing/dist
COPY --from=portada /proyecto/landing/public /proyecto/landing/public
RUN useradd --system --uid 10001 reciclaedu \
    && mkdir -p /datos \
    && python manage.py collectstatic --noinput \
    && chown -R reciclaedu /datos
USER reciclaedu
EXPOSE 8000
VOLUME ["/datos"]
CMD ["sh", "-c", "python manage.py migrate --noinput && exec gunicorn ResiduosSolidos.wsgi:application --bind 0.0.0.0:8000 --workers 1 --threads 4 --timeout 180"]
