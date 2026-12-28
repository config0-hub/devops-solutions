# Config0 DevOps workflows

`setup_codebuild_ci` installs shared build resources. `add_codebuild_ci`
connects a GitHub repository to that environment.

`env_sql` and `env_nosql` combine AWS networking and EKS with RDS or MongoDB.
`platform-eval-config0` and `platform-do` publish catalogues of child workflows.

[neon_postgres](workflows/_config0_configs/neon_postgres/_docs/README.md)
creates a managed PostgreSQL project.
[convex_project](workflows/_config0_configs/convex_project/_docs/README.md)
creates a project and its default production deployment.

## Replay

Use a run_definition input-variable set on day one. Use the same provider
environment name in the hub, `NEON_API_KEY` or `CONVEX_ACCESS_TOKEN`.
Use a dedicated Neon organization or Convex team.

Treat every writer in every GitOps repository using this hub as trusted
with its provider credentials. A writer can trigger a plan before review
and reference other parameters under `/openci-tf/env/`. Folder ownership
does not isolate credentials. If writers have different trust levels,
keep these credentials off the shared hub.

The owner supplies a hub SSM SecureString in the openci-tf region.
From the openci-tf checkout, use a protected dotenv file outside Git and
the hub credentials. For example,

```sh
AWS_REGION=ap-northeast-1 just install-ssm-env /openci-tf/env/shop/neon "$DOTENV_FILE"
```

Every Create Replay writes the runtime and state location but omits
the hub parameter path. Before planning, restore the path in the
exported folder's `.openci_tf/config.yaml` through a reviewed change.
Keep the original state key and bucket.

```yaml
ssm_env_paths:
  - /openci-tf/env/shop/neon
```

Scheduled drift can run before this change and fail authentication.
After merging the reference, repeat the check. Use approval for Replay
on latest main. Keep autonomous Replay off unless blocking checks reject
deletes and replacements. Changing the Neon organization, version or location,
or the Convex team or location, can replace a project or deployment.
Verify the live resources and check drift.

During rotation update the run_definition input set, the hub parameter and
the target SecureString identified by the resource's `ssm_name`.
Remove Run Workflow needs that target copy. A workflow Rerun refreshes it but
also reapplies the workflow inputs. Reconcile them with Git first. Verify
the new credentials before revoking the old ones. After removal, have
the owner retire the hub parameter when no other folder needs it.
