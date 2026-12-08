FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

WORKDIR /usr/src/server

RUN apt-get update && apt-get install -y \
    asterisk \
    espeak-ng \
    sox \
    mosquitto-clients \
    && rm -rf /var/lib/apt/lists/*

# Gera os áudios TTS em PT-BR (8kHz, 16-bit, mono) para a URA
RUN mkdir -p /var/lib/asterisk/sounds/custom && \
    espeak-ng -v pt-br "Atencao proprietario. Invasao detectada na residencia. Digite 1 para desativar a sirene, ou digite 2 para manter o alarme ativo." -w /tmp/alerta.wav && \
    sox /tmp/alerta.wav -r 8000 -c 1 -b 16 /var/lib/asterisk/sounds/custom/alerta_invasao.wav && \
    espeak-ng -v pt-br "Sirene desativada com sucesso." -w /tmp/desligar.wav && \
    sox /tmp/desligar.wav -r 8000 -c 1 -b 16 /var/lib/asterisk/sounds/custom/sirene_off.wav && \
    espeak-ng -v pt-br "Alarme mantido ativo. Monitoramento em andamento." -w /tmp/manter.wav && \
    sox /tmp/manter.wav -r 8000 -c 1 -b 16 /var/lib/asterisk/sounds/custom/alarme_on.wav && \
    rm -f /tmp/*.wav && \
    chown -R asterisk:asterisk /var/lib/asterisk/sounds/custom

COPY ./server/*.conf /etc/asterisk/
RUN echo "noload => chan_sip.so" >> /etc/asterisk/modules.conf

EXPOSE 5060/udp 10000-10020/udp

CMD ["/usr/sbin/asterisk", "-f", "-vvv"]
