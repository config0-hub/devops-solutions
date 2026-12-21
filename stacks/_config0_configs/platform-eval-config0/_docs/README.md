# AWS and DigitalOcean evaluation catalogue

`platform-eval-config0` registers child stacks and supplies their arguments,
labels, selectors and input-variable sets. A project selects a child with
`stack_alias` in `config0.yaml`. The catalogue itself creates no infrastructure.

## Variables

This platform declares no arguments.

## Region prerequisite: server-config

`env_nosql` and `mongodb_replica_on_ec2` configure hosts through SSM.
Both catalogue entries get `ssh_key_name`, `instance_profile_name`,
`managed_tag_key`, `managed_tag_value` and `install_name` from two selectors, `keypair_vars` (`resource_type: ssh_key_pair`) and `install_vars`
(`resource_type: ssm_ec2_exec_eventbridge_install`), both matching
`purpose: server-configuration` plus `region: <aws_default_region>`.

Install `server-euw1` with `server-config-euw1/config0.yaml` before launching
either child. The platform sets `aws_default_region` to `eu-west-1`. An install
in `ap-northeast-1` will not match those selectors, so the launch will lack
the required server-config arguments.

## Purpose namespaces

The catalogue puts `env_sql` and `env_nosql` in separate `purpose` namespaces so their
records can never satisfy each other's checks and either can be live while the other
is torn down.

| Child | `general` label | Forward selectors match |
|-------|-----------------|-------------------------|
| `env_sql` | `environment: dev`, `purpose: eval-config0-env` | `purpose: eval-config0-env` |
| `env_nosql` | `environment: dev`, `purpose: eval-config0-nosql` | `purpose: eval-config0-nosql` |

The `cloud_tags_hash` and `netvars_set_labels_hash` arguments carry the same purpose as
the child's own `general` label. `keypair_vars` and `install_vars` are unaffected: they
stay on `purpose: server-configuration`, since they match the region's pre-existing
server-config records.

Every other child stays on `purpose: eval-config0`.

## Dependencies

### Substacks
- [config0-hub:::aws_networking::aws_vpc_simple](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/aws_vpc_simple)
- [config0-hub:::config0_core::network_vars_set](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/network_vars_set)
- [config0-hub:::devops-solutions::setup_codebuild_ci](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/setup_codebuild_ci)
- [config0-hub:::devops-solutions::add_codebuild_ci](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/add_codebuild_ci)
- [config0-hub:::aws_networking::aws_nat_inst_vpc](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/aws_nat_inst_vpc)
- [config0-hub:::aws_networking::aws_nat_vpc](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/aws_nat_vpc)
- [config0-hub:::aws_storage::aws_rds](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/aws_rds)
- [config0-hub:::mongodb::mongodb_replica_on_ec2](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/mongodb_replica_on_ec2)
- [config0-hub:::aws_eks::aws_eks](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/aws_eks)
- `config0-hub:::aws_eks::aws_eks2`
- [config0-hub:::do::jenkins_on_do](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/jenkins_on_do)
- [config0-hub:::do::doks](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/doks)
- [config0-hub:::devops-solutions::env_sql](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/env_sql)
- [config0-hub:::devops-solutions::env_nosql](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/env_nosql)

## License
<pre>
Copyright (C) 2025 Gary Leong <gary@config0.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, version 3 of the License.
</pre>
