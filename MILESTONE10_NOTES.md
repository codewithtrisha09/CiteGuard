# Authentication development patch

New accounts start empty. Existing data is not migrated. Upload the original public EfficientNet PDF into an account to enable audited numerical lookup. No private data is included in this patch.

Keep `storage/auth.db` and `storage/workspaces/` out of Git and Docker build context. Existing named storage volume persists both. Use a single backend worker; global lock serializes operations. No production rate limiting, TLS, account recovery, quotas or independent security audit. Do not expose publicly. Conversation history remains client-supplied and browser-session scoped; logout clears UI state. Existing CLI remains single-user and is not an authenticated interface.

The old comparative benchmark must run against the frozen pre-authentication commit. New API requires bearer tokens. CI now creates two disposable accounts and uploads the original EfficientNet PDF. Docker and frontend execution not tested in this environment. Local auth and API tests passed (6 tests); no Gemini calls. Existing full regression suite not run.
