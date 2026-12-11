---
name: github-notification-check
description: Check the authenticated GitHub account's unread notifications and pending repository or organization invitations, summarize who invited the user and what access is offered, and handle an invitation only when explicitly requested.
---

# GitHub Notification Check

Use the authenticated GitHub CLI first. Keep inspection read-only; do not accept, decline, mark as read, unsubscribe, or otherwise change GitHub state unless the user explicitly requests that specific action.

## Check

1. Run `gh auth status` and identify the active account. If authentication is unavailable, report that clearly and stop before claiming there are no notifications.
2. Read unread notifications with `gh api notifications --paginate`.
3. Read pending repository invitations with `gh api user/repository_invitations --paginate`.
4. When organization invitations may be relevant, also inspect pending memberships with `gh api user/memberships/orgs --paginate` and select entries whose `state` is `pending`.
5. Correlate invitation notifications with the invitation endpoints. Prefer the structured invitation record over the notification title for inviter, repository, permissions, visibility, description, invitation ID, and timestamp.

Summarize the active account, number of unread notifications, and each actionable invitation. Convert timestamps to the user's local timezone. Include a clickable repository or organization link when available. Distinguish ordinary subscribed, review-request, mention, CI, and security notifications from invitations. If no invitations exist, say so without implying that all GitHub notifications are empty.

## Handle an Invitation

Treat accepting or declining as a separate mutation that requires an explicit user instruction and an exact target. Reuse the invitation ID obtained during the current check when it is still unambiguous; otherwise refresh the pending invitation list before acting.

- Accept a repository invitation with `gh api --method PATCH user/repository_invitations/{invitation_id}`.
- Decline a repository invitation with `gh api --method DELETE user/repository_invitations/{invitation_id}`.
- For organization membership, first resolve the exact organization from a pending membership record, then use the authenticated-membership endpoint appropriate to the requested action.

After a mutation, verify both that the pending invitation disappeared and that the resulting access state matches the request. For a repository acceptance, inspect `gh api repos/{owner}/{repo}` and report the returned permissions rather than inferring them. Do not mark the related notification as read unless the user separately asks for that.

## Failure Boundaries

Do not expose tokens or credential material. A failed detail endpoint does not invalidate a successful list result; fall back to the invitation object already returned. If GitHub reports missing scopes, SSO restrictions, an expired invitation, or a changed invitation ID, report the exact blocker and do not retry a mutation against a guessed target.
