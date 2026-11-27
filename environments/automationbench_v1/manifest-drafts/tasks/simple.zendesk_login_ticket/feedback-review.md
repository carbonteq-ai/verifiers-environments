# Review of `simple.zendesk_login_ticket`

The request supplies the exact Zendesk subject, high priority, and group ID. The writer accepts either high or normal priority for the supplied group. A one-field priority contrast demonstrates that the gate catches an otherwise correctly assigned ticket. The native replay checks the requested ticket, the correct group despite the wrong priority, and preservation of the existing unrelated ticket. The wrong-group and repeat controls remain in place. The writer stores the group ID and the packet provides no group-directory lookup.
