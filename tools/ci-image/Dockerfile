# Runner image of tools/ci-local.sh: act's image plus what the job would download on each run.
FROM catthehacker/ubuntu:act-latest
ARG PLAYWRIGHT_VERSION
ARG CCSH_VERSION
RUN npx --yes "playwright@${PLAYWRIGHT_VERSION:?}" install --with-deps chromium
# Outside Node's own folder, so that the Node of setup-node in the job finds it.
RUN npm install --global --prefix /usr/local "codecharta-analysis@${CCSH_VERSION:?}"
