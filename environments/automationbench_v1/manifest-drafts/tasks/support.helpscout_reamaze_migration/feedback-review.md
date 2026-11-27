# Wave 59 public evidence review

Closing changes only the status of the noted source conversation. The paired native calls differ by a mailbox move. Both native writes close the conversation, but the extra field moves it. Migration completeness, contact deduplication and mapping playbook retrieval remain separate.

The retained baseline cases use synthetic records. See the author receipt for current validation.

The native writer ignores empty tags and mailbox arguments. A nonempty mailbox changes the conversation destination, and a JSON-encoded empty tags list can clear existing tags. The close decision retains the fixed status and note receipt. Preservation uses guidance and native effect checks, so the stage cannot distinguish no-op values from an unauthorized extra mutation.
