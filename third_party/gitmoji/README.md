# gitmoji

This directory holds the gitmoji list. People and scripts read it without network access.

- Upstream: <https://github.com/carloscuesta/gitmoji>
- Tag: [`v3.15.0`](https://github.com/carloscuesta/gitmoji/tree/v3.15.0)
- Commit: `c3c608d9c51a36b5d2c1056f5f5d3812a4104636`
- Licence: MIT, see [LICENSE](LICENSE)

| File            | Upstream path                        |
|-----------------|--------------------------------------|
| `gitmojis.json` | `packages/gitmojis/src/gitmojis.json` |
| `LICENSE`       | `LICENSE`                            |

Both files are byte for byte copies. Do not edit or reformat them.

## Update

1. Select a release tag in the upstream repository.
2. Set `tag` to that tag, then run these commands from the repository root:

   ```bash
   tag=v3.15.0
   base=https://raw.githubusercontent.com/carloscuesta/gitmoji/$tag
   curl -fsSL -o third_party/gitmoji/gitmojis.json "$base/packages/gitmojis/src/gitmojis.json"
   curl -fsSL -o third_party/gitmoji/LICENSE "$base/LICENSE"
   ```

3. Get the Git blob ID of each file at the tag:

   ```bash
   api=repos/carloscuesta/gitmoji/contents
   gh api "$api/packages/gitmojis/src/gitmojis.json?ref=$tag" --jq .sha
   gh api "$api/LICENSE?ref=$tag" --jq .sha
   ```

4. Compare them with the output of this command:

   ```bash
   git hash-object --no-filters third_party/gitmoji/gitmojis.json third_party/gitmoji/LICENSE
   ```

5. Write the new tag and its commit in this file.
6. Run `uv run pytest tests/python/test_commit_msg.py`.
