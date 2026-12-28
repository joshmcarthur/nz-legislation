#!/bin/sh
# Runs one update of the data repository and pushes it. It's safe to run again.
# Needs REMOTE. Keep /data on a volume, or every run starts with a full clone.
set -euf
repo=/data/legislation.git
refs='+refs/heads/*:refs/heads/* +refs/works/*:refs/works/* +refs/tags/*:refs/tags/*'

[ -d "$repo" ] || git init -q --bare "$repo"
# An earlier run may have stopped before its push, so trust the remote's copy.
# This line stops the job if the remote can't be read.
branches=$(git ls-remote --heads "$REMOTE" xml)
if [ -n "$branches" ]; then
    # shellcheck disable=SC2086 # three refspecs, split on purpose
    git -C "$repo" fetch -q --prune --no-auto-maintenance "$REMOTE" $refs
fi

command=$1
shift
status=0
python -m nzleg "$command" --repo "$repo" "$@" || status=$?
# 75 means that the site blocked us or some files failed. What is here is still good.
[ "$status" -eq 0 ] || [ "$status" -eq 75 ] || exit "$status"

# No force: the push fails if someone else changed these branches.
git -C "$repo" push -q --atomic "$REMOTE" refs/heads/main refs/heads/guide refs/heads/xml \
    'refs/works/*:refs/works/*' 'refs/tags/*:refs/tags/*'
git -C "$repo" gc -q --auto
exit "$status"
