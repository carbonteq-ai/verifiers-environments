# Public feedback review

A Gmail direct-ID lookup can return an archived message despite the inbox filter. Public controls vary the returned label while holding body and proposed Asana write constant. Two native cases fetch equivalent synthetic client messages with different labels and make the identical create call. Both writes succeed, so the label check belongs in feedback before creation. The archived read with no create preserves the existing task. Native Gmail returns a numeric date, and recency, client identity and request intent still need verification.
