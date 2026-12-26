# Create a Convex project and its production deployment

Draft. Live validation is pending.

Run `config0-hub:::devops-solutions::convex_project` for a new app.
Use the numeric `convex_team_id` from team settings. For example, set
`convex_project_name=shop` and `deployment_region=aws-eu-west-1`.
The [pinned community provider](https://github.com/srs/terraform-provider-convex/tree/v0.2.0)
also supports `aws-us-east-1`. The management API is global. The location
belongs to the production deployment. Changing it replaces the deployment.

Provide a team token as `CONVEX_ACCESS_TOKEN` in a run_definition input-variable
set. Use a dedicated team and protect its GitOps repo. The token can
manage other resources in that team. Follow the
[Replay steps](../../../../README.md#replay) using the same environment
name and a dedicated hub parameter, for example `/openci-tf/env/shop/convex`.

Expect one new project and one default production deployment. Verify
`convex_project_id`, `deployment_name` and `deployment_url` against the
team dashboard. Check that dashboard edits require confirmation and
function logs stay off for connected clients. Manage application code,
environment secrets and deploy keys separately. Block any unexpected
replacement or delete. Removing a project can remove its data.
