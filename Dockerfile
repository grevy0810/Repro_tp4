# Reproduction environment for Jiang et al. (ACL Findings 2023), "gzip beats BERT".
# The original README asks for Python 3.7 + original_codebase/requirements.txt.
# Base image pinned by digest (tag 3.7.17-slim-bullseye, pulled 2026-12-07).
FROM python:3.7.17-slim-bullseye@sha256:603879aeff06df23f0d392a19f7ce02aa85e14e6b4d25fd9647b116e0cb93467

ARG NPC_GZIP_COMMIT=928659e5f17c872fed96581583dc520ca1fd0769

# Debian 11 (bullseye) is end-of-life: deb.debian.org returns 404 for its packages.
# Use the snapshot.debian.org lines shipped (commented) in the image itself, dated
# 2023-09-19, which also freezes the system packages at the time of the paper.
RUN sed -i -e 's/^deb /# deb /' -e 's/^# deb http:\/\/snapshot/deb http:\/\/snapshot/' \
      /etc/apt/sources.list \
 && apt-get -o Acquire::Check-Valid-Until=false update \
 && apt-get install -y --no-install-recommends git ca-certificates curl unzip time \
 && rm -rf /var/lib/apt/lists/*

# Original code, pinned to the last commit of the authors' repository (checked 2026-12-07).
RUN git clone https://github.com/bazingagin/npc_gzip /opt/npc_gzip \
 && git -C /opt/npc_gzip checkout "${NPC_GZIP_COMMIT}" \
 && git -C /opt/npc_gzip rev-parse HEAD > /opt/npc_gzip_commit.txt

# Exact versions from original_codebase/requirements.txt.
# Deviation: torch comes from the CPU wheel index (1.13.1+cpu) instead of the default
# CUDA wheel; the method never uses the GPU, torch is only imported by torchtext.
# constraints-2023.txt pins the transitive dependencies (see that file); no source
# builds are allowed, so a missing wheel fails loudly instead of compiling.
COPY constraints-2023.txt /opt/constraints-2023.txt
RUN pip install --no-cache-dir --only-binary=:all: \
      --extra-index-url https://download.pytorch.org/whl/cpu \
      -r /opt/npc_gzip/original_codebase/requirements.txt \
      -c /opt/constraints-2023.txt \
 && pip freeze > /opt/pip-freeze.txt

ENV PYTHONHASHSEED=0 \
    HF_HOME=/work/cache/huggingface \
    NPC_CODE=/opt/npc_gzip/original_codebase \
    HOME=/tmp

WORKDIR /work
CMD ["bash", "scripts/run_all.sh"]
