# Calendar invite and reply
The same-sender decoy receives the reply when the call uses its thread ID. A recipient/body assertion passes even though the thread-specific native check fails. The simulator also accepts a message-ID selector for the intended thread. The proposed hard thread_id binding was held so the manifest can preserve that legitimate native path.

The instruction tells the model to use the verified target thread or message ID. A shared binding needs to qualify both forms with native selector precedence. Event timing, copied values, and event-before-reply ordering still rely on the email, instruction, and native effect checks.
