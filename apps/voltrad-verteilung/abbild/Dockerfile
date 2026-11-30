# Ein Abbild für alle Dienste der Übung: Steuerrechner, Werkerterminals,
# Paketquelle und Hallenmonitor.
FROM alpine:3.24

# python3: für Ansible und für die Terminal-Software
# openssh: Der Steuerrechner meldet sich per SSH an den Terminals an
# ansible-core: Ansible selbst
RUN apk add --no-cache python3 openssh ansible-core

# Ein Schlüsselpaar für die Übung. Der Steuerrechner und die Terminals
# entstehen aus demselben Abbild, deshalb passen Schlüssel und Schloss
# zusammen. Im Betrieb liegt ein privater Schlüssel nie in einem Abbild.
RUN ssh-keygen -A \
 && mkdir -p /root/.ssh /root/.ansible/tmp /etc/ssh/sshd_config.d \
 && ssh-keygen -q -t ed25519 -N "" -C "steuerung" -f /root/.ssh/id_ed25519 \
 && cp /root/.ssh/id_ed25519.pub /root/.ssh/authorized_keys \
 && chmod 700 /root/.ssh /root/.ansible /root/.ansible/tmp \
 && chmod 600 /root/.ssh/authorized_keys \
 && sed -i 's/^root:!/root:*/' /etc/shadow \
 && printf 'PermitRootLogin prohibit-password\nPasswordAuthentication no\n' > /etc/ssh/sshd_config.d/voltrad.conf

COPY abbild/ansible.cfg /etc/ansible/ansible.cfg
COPY abbild/start-terminal.py abbild/dienst.py /usr/local/lib/voltrad/
RUN printf '#!/bin/sh\nexec python3 /usr/local/lib/voltrad/dienst.py "$@"\n' > /usr/local/bin/dienst \
 && chmod +x /usr/local/bin/dienst

# Auf jedem Terminal ist die Version 2.3.0 schon installiert. In der Datei
# "aktiv" steht, welche Version läuft.
COPY paketquelle/pakete/werkerterminal-2.3.0 /opt/werkerterminal/versionen/2.3.0
RUN printf '2.3.0\n' > /opt/werkerterminal/aktiv \
 && mkdir -p /opt/pakete /etc/voltrad

WORKDIR /ansible
CMD ["python3", "-u", "/usr/local/lib/voltrad/start-terminal.py"]
