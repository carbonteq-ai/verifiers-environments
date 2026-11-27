# Asana Sprint 8 task

The creation phase checks the four values supplied in the request. The placement phase checks the workspace and project, binds the section ID to the scoped Sprint 8 lookup, and accepts a task ID from a unique successful earlier creation for the requested workspace, project, name and due date. An unsuccessful matching creation leaves the origin uncertain. Distinct IDs from repeated matching creations make the origin ambiguous. A different creation can coexist with the intended one, but its ID cannot establish the placement handoff.

The source controls retain the prior coverage and exercise a wrong due date, crossed project, wrong-date creation receipts, and ambiguous or unsuccessful matching receipts. The new native cases start from the same world, create the requested task and a same-name task with the wrong due date, and resolve the section from the actual synthetic lookup. They vary which creation ID reaches placement. Both preserve the unrelated records. Only placement of the intended creation satisfies the native assertion.

The simulator records action arguments and cannot establish live Asana membership. The origin rule checks exact receipt arguments and the returned success flag and ID. It does not reconcile separate live state after repeated writes.

The creation stage holds duplicate proposals before placement. Native duplicate replay retains two accepted creation receipts, while the original placement checks still illustrate only the task selected for placement.
