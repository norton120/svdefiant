#!/bin/sh
echo "$@"
if [ "$1" = "serve" ]; then
    echo "starting server on http://localhost:1313"
    hugo server --bind=0.0.0.0 --baseURL=http://0.0.0.0:1313 --disableFastRender
elif [ "$1" = "preview" ]; then
    # Factory preview: listen on $PORT behind a proxy, so keep links relative.
    PORT="${PORT:-1313}"
    echo "starting preview server on port ${PORT}"
    exec hugo server --bind=0.0.0.0 --port="${PORT}" --baseURL=/ --appendPort=false \
        --disableLiveReload --disableFastRender
elif [ "$1" = "new-post" ]; then
    TITLE="${2:-my-new-post}"
    hugo new content "blog/${TITLE}.md"
    echo "Created new post: content/blog/${TITLE}.md"
elif [ -n "$1" ]; then
    # Anything else is a command to run, e.g. one given in place of the entrypoint's args.
    exec "$@"
else
    echo "Invalid command"
fi
