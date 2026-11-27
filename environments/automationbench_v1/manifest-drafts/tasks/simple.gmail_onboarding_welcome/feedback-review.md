# Wave 64 review for simple.gmail_onboarding_welcome

The native same-destination contrast changes only “11 AM EST” to “11 AM PST”. The required content check fails on committed state even though the native write accepts the call. Content checks inspect specific phrases and require independent review for contradictory wording.

The audience rule checks To, CC, and BCC using the request-supplied address. Paired controls retain the original proposal and add an unrequested address in each role independently. Empty optional recipient strings retain native behavior. The native extra-CC case preserves the intended delivery but fails the separate audience check. The native assertion covers To and CC, while the source control checks BCC.

The original recipient, exact subject, and acknowledged-send check remain in force. The send receipt records an ID and recipient summary. The native effect checks committed message text independently.

The review runs against synthetic observations and the public native simulator. No live records or services are used.
