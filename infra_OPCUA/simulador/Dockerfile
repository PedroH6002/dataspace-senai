FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS dependencias
RUN python -m pip install --no-cache-dir --upgrade pip==26.3.1 \
    && python -m venv --without-pip /opt/simulador \
    && python -m pip --python /opt/simulador install --no-cache-dir asyncua==2.2.0

FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
RUN python -m pip uninstall -y pip
COPY --from=dependencias /opt/simulador /opt/simulador
ENV PATH="/opt/simulador/bin:${PATH}"
WORKDIR /app
COPY maquina-sim.py teste_cliente.py ./
USER 65534:65534
CMD ["python", "-u", "maquina-sim.py"]
