FROM hugomods/hugo:exts-0.147.0
COPY . /src
WORKDIR /src
RUN [[ -f package-lock.json || -f npm-shrinkwrap.json ]] && npm ci || true
# Previews have no internet: fetch the theme module into _vendor/ at build time.
RUN hugo mod vendor
ENTRYPOINT ["/bin/sh", "./startup.sh"]
