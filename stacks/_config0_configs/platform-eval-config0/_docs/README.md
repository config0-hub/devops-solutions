# AWS Platform Configuration

## Description
This stack configures a platform environment including networking, security groups, and various AWS services. It sets up infrastructure for development, evaluation, and deployment of applications in AWS and DigitalOcean cloud environments.

## Variables

This platform declares no arguments.

## Region prerequisite: server-config

`env_nosql`, `env_streaming`, `mongodb_replica_on_ec2` and `kafka_on_ec2` configure their
hosts over the SSM executor - there is no bastion host. All four catalogue entries pre-set `ssh_key_name`,
`instance_profile_name`, `managed_tag_key`, `managed_tag_value` and `install_name` off
two selectors, `keypair_vars` (`resource_type: ssh_key_pair`) and `install_vars`
(`resource_type: ssm_ec2_exec_eventbridge_install`), both matching
`purpose: server-configuration` plus `region: <aws_default_region>`.

Those records come from the region's server-config install, run once per region. The
platform pins `aws_default_region` (currently `eu-west-1`), so the **`server-euw1`
install (`server-config-euw1/config0.yaml`) must already be present in the platform's
region** before any of the four children is launched - not the `ap-northeast-1` `server-config`
install. Without it the two selectors match nothing and the launch fails on the required
server-config arguments.

## Purpose namespaces

The catalogue puts `env_sql` and `env_nosql` in separate `purpose` namespaces so their
records can never satisfy each other's checks and either can be live while the other
is torn down. `env_streaming` shares `env_sql`'s namespace:

| Child | `general` label | Forward selectors match |
|-------|-----------------|-------------------------|
| `env_sql` | `environment: dev`, `purpose: eval-config0-env` | `purpose: eval-config0-env` |
| `env_nosql` | `environment: dev`, `purpose: eval-config0-nosql` | `purpose: eval-config0-nosql` |
| `env_streaming` | `environment: dev`, `purpose: eval-config0-env` | `purpose: eval-config0-env` |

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
- [config0-hub:::kafka::kafka_on_ec2](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/kafka_on_ec2)
- [config0-hub:::aws_eks::aws_eks](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/aws_eks)
- [config0-hub:::do::jenkins_on_do](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/jenkins_on_do)
- [config0-hub:::do::doks](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/doks)
- [config0-hub:::devops-solutions::env_sql](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/env_sql)
- [config0-hub:::devops-solutions::env_nosql](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/env_nosql)
- [config0-hub:::devops-solutions::env_streaming](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/env_streaming)

## License
<pre>
Copyright (C) 2025 Gary Leong <gary@config0.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, version 3 of the License.
</pre>