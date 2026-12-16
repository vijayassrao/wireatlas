# WireAtlas maintenance instructions

For every completed project update, follow these steps without waiting for a separate documentation request.

1. Read README.md, CHANGELOG.md and docs/PROJECT.md. Check the working tree, existing tags and remote history. Preserve user changes.
2. Use synthetic drawings only. Keep company material, local inputs, exports, personal data and secrets outside the repository, issues and screenshots.
3. Add regression coverage for changed behavior. Run the tests and relevant review steps in docs/PROJECT.md. Record results, failures and anything untested.
4. Update README.md for current setup and use. Append project notes covering decisions, limitations, validation and next steps. Add a new CHANGELOG.md entry with upgrade instructions. Keep previous entries.
5. Commit reviewed files in new commits. Preserve all prior commits, tags and releases. Never force-push, rewrite published history or reuse a version. Use a new corrective commit to undo a change.
6. For each completed, tested version, create a new annotated vMAJOR.MINOR.PATCH tag. Publish the commit and tag to the confirmed WireAtlas repository and create a GitHub release from that version's notes. Verify the public URL and commit before reporting publication. If blocked, keep the work locally and report the exact blocker.
