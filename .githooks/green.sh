# shellcheck shell=bash
# Which file states passed every check. Sourced by pre-push and tools/ci-local.sh, not run.
# Documents (*.md, .agents/) are no part of a state. All worktrees share the records.

# Key of the committed files of a revision, HEAD by default. Fails rather than hash a partial list.
green_key() {
  local files
  files=$(git -c core.quotePath=false ls-tree -r --full-tree "${1:-HEAD}") || return 1
  files=$(awk -F'\t' '$2 !~ /\.md$/ && $2 !~ /^\.agents\//' <<<"$files") || return 1
  git hash-object --stdin <<<"$files"
}

# Nothing uncommitted or untracked besides documents.
green_clean() {
  local changes
  changes=$(git --no-optional-locks status --porcelain --untracked-files=all --no-renames \
    -- ':(top)' ':(top,exclude)*.md' ':(top,exclude).agents') || return 1
  [ -z "$changes" ]
}

green_folder() {
  echo "$(git rev-parse --path-format=absolute --git-common-dir)/green"
}

green_known() {
  [ -f "$(green_folder)/$1" ]
}

green_drop() {
  rm -f "$(green_folder)/$1"
}

green_store() {
  local folder
  folder=$(green_folder)
  mkdir -p "$folder" && : >"$folder/$1"
}
