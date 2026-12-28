#!/bin/sh
# Runs one update of the data repository and pushes it. Safe to run again.
# Needs REMOTE. Keep /data on a volume to avoid a full clone each time.
set -euf
repo=/data/legislation.git
refs='+refs/heads/*:refs/heads/* +refs/works/*:refs/works/* +refs/tags/*:refs/tags/*'

[ -d "$repo" ] || git init -q --bare "$repo"
# The remote is right if an earlier run stopped before its push.
# If the remote cannot be read, this line stops the job.
branches=$(git ls-remote --heads "$REMOTE" xml)
if [ -n "$branches" ]; then
    # shellcheck disable=SC2086 # three refspecs, split on purpose
    git -C "$repo" fetch -q --prune --no-auto-maintenance "$REMOTE" $refs
fi

command=$1
shift
python -m nzleg "$command" --repo "$repo" "$@"

# No force: the push fails if someone else changed these branches.
git -C "$repo" push -q --atomic "$REMOTE" refs/heads/main refs/heads/guide refs/heads/xml \
    'refs/works/*:refs/works/*' 'refs/tags/*:refs/tags/*'
git -C "$repo" gc -q --auto
