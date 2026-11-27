# Review of `simple.zoom_customer_training`

The request authorizes one Zoom creation. The decision controls check the request-supplied identity and settings and hold an acknowledged repeat. Start-time equivalence requires semantic review. The writer parses ISO timestamps, stores the offset and timezone separately, and accepts an hour-late start while the other arguments remain valid.

The native replay changes only the start time in the wrong-hour case and preserves the existing meeting. A UTC representation of the intended instant also succeeds. The original offset assertion remains representation-specific and reports the alternate encoding as distinct. The decision cross-check leaves both representations available. The request names EST. The fixture uses literal UTC−05:00, which differs from Eastern daylight time on this March date. All meetings and credentials used for replay are synthetic.
