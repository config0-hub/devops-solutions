# Create managed PostgreSQL in a Neon organization

Draft. Live validation is pending.

Use `config0-hub:::devops-solutions::neon_postgres` to create a new
project with its primary compute, default branch and database. Supply an
organization API key as `NEON_API_KEY` in a run_definition input-variable set.
An organization key can manage other projects. Limit who can change
or run this workflow.

For example, set `neon_org_id` to your organization ID, `neon_project=shop`,
`database_name=cart` and `neon_region_id=aws-ap-southeast-1`.
Choose a supported [project location](https://neon.com/docs/introduction/regions).
The management API is global. The location belongs to the database.
The default `postgres_version` is 17. On plans with IP Allow, set
`allowed_ips` to the trusted client addresses. Without a list the endpoint
uses Neon's default public network access and requires authentication.

The [Neon provider](https://github.com/neondatabase/terraform-provider-neon/tree/v0.19.0-beta.5)
is pinned to a beta release. Password storage is off. The owner should
set a fresh password in Neon, keep it in the application secret store
and provision a dedicated application role. Check `neon_project_id`,
`branch_id`, `database_host` and `database_name`. Verify TLS with full
certificate checks and run `SELECT current_database()` from the client.
Reject unexpected replacements, especially when changing version or
location. Follow the [Replay steps](../../../../README.md#replay).
