FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    baresip \
    python3 \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir -p /root/.baresip
COPY ./proprietario/accounts /root/.baresip/accounts
COPY ./proprietario/config /root/.baresip/config
RUN python3 -c "import wave; w=wave.open('/root/.baresip/silencio.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(b'\x00'*8000*2*30); w.close()"
COPY ./proprietario/web_phone.py /app/web_phone.py

EXPOSE 8080

CMD ["python3", "-u", "/app/web_phone.py"]
