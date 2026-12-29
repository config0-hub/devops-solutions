# AWS VPC, network variable set and NAT instance

The workflow creates `<env_name>-vpc`, records `<env_name>-network_vars_set`,
then calls `aws_nat_inst_vpc`. The NAT instance job checks `vpc_id`,
`public_subnet_ids` and `private_route_table_id` at run time. Although the
workflow declares these arguments as optional, that job fails if any is missing.

## Variables

### Required Variables

| Name | Description | Default |
|------|-------------|---------|
| env_name | Prefix for the VPC and network variable set names | &nbsp; |

### Optional Variables

| Name | Description | Default |
|------|-------------|---------|
| eks_cluster | EKS cluster name for the VPC tags; defaults to `<env_name>-eks` when unset | `null` |
| aws_default_region | Default AWS region | `eu-west-1` |
| cloud_tags_hash | Resource tags for cloud provider | &nbsp; |
| vars_set_arguments_hash | Optional encoded arguments for `network_vars_set`. | &nbsp; |
| vars_set_labels_hash | Encoded labels for `network_vars_set` | Cloud tags with `env_name` and `aws_default_region` |
| vpc_id | VPC network identifier | `null` |
| public_subnet_ids | Public subnet IDs | &nbsp; |
| private_route_table_id | Private route table ID | &nbsp; |
| nat_instance_types | NAT instance compute types | `t3.nano,t3a.nano` |

## Dependencies

### Subworkflows

- [config0-hub:::aws_networking::aws_vpc_simple](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/aws_vpc_simple)
- [config0-hub:::config0_core::network_vars_set](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/network_vars_set)
- [config0-hub:::aws_networking::aws_nat_inst_vpc](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/aws_nat_inst_vpc)

## License
<pre>
Copyright (C) 2025 Gary Leong <gary@config0.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.
</pre>
