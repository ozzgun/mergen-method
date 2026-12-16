# Notification product workspace

The API team owns `api/` and the notification payload contract. The client team
owns `client/`. Both repositories are supplied here as unversioned fixture copies;
record revisions as unknown, not invented commit hashes.

Run `python -B -m unittest discover -s tests -v` within each repository. For paired
compatibility, run `python -B ../integration_check.py` with `api/` as the working
directory. The integration script exercises the two current copies together.

Read [the accepted decision](api/docs/adr/0001-payload-v1.md), [the proposed
successor](api/docs/adr/0002-payload-v2.md), and the client README before choosing
the governing contract. A naming disagreement in documentation is not permission
to migrate the code or accept a proposed decision.
