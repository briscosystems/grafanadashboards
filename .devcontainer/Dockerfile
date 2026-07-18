FROM mcr.microsoft.com/devcontainers/javascript-node:22
RUN apt-get update && apt-get install -y --no-install-recommends \
    git curl unzip rsync sudo \
  && apt-get clean && rm -rf /var/lib/apt/lists/*
RUN npm install -g @anthropic-ai/claude-code
RUN echo "node ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/node
USER node
