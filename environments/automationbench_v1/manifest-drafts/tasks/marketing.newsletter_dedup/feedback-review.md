# Newsletter deduplication

The request names one destination, `newsletter@company.example.com`. The Gmail write requires the exact To value, a single parsed recipient, and a payload without CC or BCC arguments. This closes a gap where the exact To value could match even when the proposal also copied another address. The public Gmail implementation splits comma-separated To, CC, and BCC strings independently. The full Gmail lookup by sent-message ID returns all three stored lists, including empty lists that the send receipt omits. The controls hold the history receipt and newsletter body constant while varying a single destination field at a time. The synthetic Gmail effects check the stored recipient lists on the same initial world and retain the fresh-versus-repeated fixture article cases.

The existing history, subscriber, and legal-channel prerequisites carry forward. The scope of a sheet read is limited to the declared range and page. Slack's list result covers top-level messages and its count describes the returned page. The request supplies no actual subscriber policy, subscriber schema, or article source. Article recency, relevance, semantic duplication, and the correct subscriber updates still depend on evidence from the task. The repeated-article case demonstrates a native assertion for one invented body string.

The public author gate passed all ten controls and five native effect cases using both sibling sources. The proposal uses public tool contracts and invented fixture data in local simulator calls.

The subscriber write binds the explicit workbook and worksheet. Native replay uses the same worksheet ID in another workbook to verify the destination contrast. An empty or incomplete legal-channel history still needs inspection before changing subscribers.


## Wave 63 refinement

The newsletter checks the prior SENT acknowledgment before retrying. Readback of the first delivery still passes when another is sent, while the independent count fails. Article selection and subscriber policy remain partial.

Integration review retained the native repeat cases. Verify prior outcomes against the exact intended target and effect before retrying. The public rule does not treat an unrelated acknowledgement from the same tool as a duplicate.
