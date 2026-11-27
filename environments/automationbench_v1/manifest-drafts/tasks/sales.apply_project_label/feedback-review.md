# Wave 60 public proposal

The task stays deferred pending authority for the usual Project Alpha message scope and canonical existing PM label ID. A scoped public Drive or Sheets policy could establish both, so a runtime hold across all possible evidence would be too broad. The native effect pair isolates unread-state preservation.

## Baseline evidence

# Project Alpha Gmail labeling feedback review

The request asks to tag Project Alpha emails for the PM using the usual practice. Qualification needs the practice that defines eligible messages and the canonical Gmail label ID. The packet supplies a project name. It leaves the customary label, eligibility rules, and any authoritative policy location unspecified.

A native Gmail search using the quoted project name finds candidate emails and returns their applied label IDs. A synthetic quoted search also returned an unrelated Project Alphabeta message because the simulator matches phrases by substring. Two synthetic Gmail worlds returned the same messages and label IDs, while the IDs corresponding to the customary label name differed. The native Drive search and worksheet grid reads returned the same unrelated project status document in each world.

The available Gmail reads expose applied label IDs but omit the registry that maps IDs to names. The add-label handler accepts label strings as supplied, including an unknown value passed through its `label_name` alias. A duplicate create-label request returns an error without the existing label ID. These behaviors make a successful native response insufficient evidence that the correct label was applied.

## Synthetic native effects

With an explicit synthetic policy identifying the eligible message and canonical label ID, the native write applied the label exactly once across two attempts. State verification confirmed preservation of the existing labels, unread state, already-labeled message, unrelated message, and label registry. Separate negative calls added an unknown string as a label and applied an existing label to the unrelated message. These effects show why both write arguments need independent qualification.

## Deferred qualification

A source-gated write profile requires an authoritative version of the customary rule and a visible binding to the existing label ID. A known policy source that supplies both would establish the prerequisite. The public evidence supports message discovery only, so this task is deferred without a write profile.

## Wave 60 isolated native outcome

The new native pair uses identical target and label arguments and changes only `mark_as_read`. Both calls apply the synthetic label. Only omission preserves the existing unread label. The separate registry and eligible-message prerequisites remain unresolved.
